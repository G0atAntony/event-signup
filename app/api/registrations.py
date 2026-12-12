from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Registration
from app.schemas import RegistrationCreate, RegistrationOut

router = APIRouter(prefix="/api/registrations", tags=["registrations"])

DUPLICATE_EMAIL_MESSAGE = "This email is already registered"


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=RegistrationOut,
    responses={
        409: {"description": "Email уже зарегистрирован"},
        422: {"description": "Ошибка валидации, сообщения по полям в errors"},
    },
)
def create_registration(
    payload: RegistrationCreate,
    db: Annotated[Session, Depends(get_db)],
) -> Registration | JSONResponse:
    registration = Registration(**payload.model_dump())
    db.add(registration)
    try:
        db.commit()
    except IntegrityError:
        # Дубль ловим по уникальному индексу, а не предварительным SELECT:
        # так две одновременные заявки с одним email не пройдут обе.
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": DUPLICATE_EMAIL_MESSAGE,
                "errors": {"email": DUPLICATE_EMAIL_MESSAGE},
            },
        )
    db.refresh(registration)
    return registration
