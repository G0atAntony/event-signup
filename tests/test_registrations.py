import uuid
from datetime import datetime

import pytest
from sqlalchemy import func, select

from app.models import Registration

URL = "/api/registrations"


def valid_payload(**overrides) -> dict:
    payload = {
        "full_name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "(212) 555-0123",
    }
    payload.update(overrides)
    return payload


def count_registrations(db_session) -> int:
    return db_session.scalar(select(func.count()).select_from(Registration))


def test_creates_registration(client, db_session):
    response = client.post(URL, json=valid_payload())

    assert response.status_code == 201
    body = response.json()
    assert uuid.UUID(body["id"])
    assert body["full_name"] == "Jane Doe"
    assert body["email"] == "jane@example.com"
    assert body["phone"] == "+12125550123"
    assert datetime.fromisoformat(body["created_at"])

    saved = db_session.scalars(select(Registration)).one()
    assert saved.email == "jane@example.com"
    assert saved.phone == "+12125550123"


def test_normalizes_input(client):
    response = client.post(
        URL,
        json=valid_payload(
            full_name="  Jane    Doe ",
            email="Jane.Doe@Example.COM",
            phone="+1 212.555.0123",
        ),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["full_name"] == "Jane Doe"
    assert body["email"] == "jane.doe@example.com"
    assert body["phone"] == "+12125550123"


def test_duplicate_email_returns_409(client, db_session):
    assert client.post(URL, json=valid_payload()).status_code == 201

    response = client.post(
        URL,
        json=valid_payload(full_name="Another Jane", email="JANE@example.com"),
    )

    assert response.status_code == 409
    assert response.json()["errors"] == {"email": "This email is already registered"}
    assert count_registrations(db_session) == 1


def test_session_still_usable_after_duplicate(client):
    client.post(URL, json=valid_payload())
    client.post(URL, json=valid_payload())

    response = client.post(URL, json=valid_payload(email="other@example.com"))

    assert response.status_code == 201


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("full_name", ""),
        ("full_name", "J"),
        ("full_name", "   "),
        ("full_name", "J" * 101),
        ("email", "not-an-email"),
        ("email", "jane@"),
        ("email", ""),
        ("phone", "+44 20 7946 0958"),
        ("phone", "555-0123"),
        ("phone", ""),
    ],
)
def test_invalid_field_returns_422_with_message(client, db_session, field, value):
    response = client.post(URL, json=valid_payload(**{field: value}))

    assert response.status_code == 422
    errors = response.json()["errors"]
    assert list(errors) == [field]
    assert errors[field]
    assert "Value error" not in errors[field]
    assert count_registrations(db_session) == 0


def test_full_name_boundaries(client):
    assert client.post(URL, json=valid_payload(full_name="Al")).status_code == 201
    response = client.post(URL, json=valid_payload(full_name="A" * 100, email="long@example.com"))
    assert response.status_code == 201


def test_missing_fields_reported_separately(client):
    response = client.post(URL, json={})

    assert response.status_code == 422
    assert response.json()["errors"] == {
        "full_name": "This field is required",
        "email": "This field is required",
        "phone": "This field is required",
    }


def test_non_us_phone_message(client):
    response = client.post(URL, json=valid_payload(phone="+7 912 345-67-89"))

    assert response.status_code == 422
    assert "10 digits" in response.json()["errors"]["phone"]


def test_invalid_json_returns_422(client):
    response = client.post(URL, content="{not json", headers={"Content-Type": "application/json"})

    assert response.status_code == 422
    assert response.json()["errors"] == {}


def test_extra_fields_are_ignored(client):
    response = client.post(URL, json=valid_payload(id=str(uuid.uuid4()), is_admin=True))

    assert response.status_code == 201
