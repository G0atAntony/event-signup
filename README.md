# Event Sign-Up

Веб-приложение для регистрации участников на мероприятие: форма из трёх полей,
подтверждение, заявка в базе, Google Sheets и Telegram.

Учебный проект по реальному ТЗ с фриланс-биржи. Сейчас готов первый этап: API регистрации,
база и тесты. Форма, письма, n8n, админка и деплой — в работе.

## Стек

- Python 3.12, FastAPI, Pydantic
- PostgreSQL, SQLAlchemy 2.0, Alembic
- pytest, httpx, ruff
- Docker, Docker Compose

## Запуск в Docker

```bash
cp .env.example .env
docker compose up --build
```

API: http://localhost:8000, документация: http://localhost:8000/docs.
Миграции накатываются автоматически при старте контейнера.

## Запуск локально, без Docker для приложения

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows; на macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
docker compose up -d db       # только база
alembic upgrade head
uvicorn app.main:app --reload
```

## API

| Метод и путь | Ответ |
| --- | --- |
| `POST /api/registrations` | 201 — заявка создана, 409 — email уже зарегистрирован, 422 — ошибка в полях |
| `GET /health` | `{"status": "ok"}` |

Пример запроса:

```bash
curl -X POST http://localhost:8000/api/registrations \
  -H "Content-Type: application/json" \
  -d '{"full_name": "Jane Doe", "email": "jane@example.com", "phone": "(212) 555-0123"}'
```

Ошибки 409 и 422 возвращаются в одном формате, сообщение лежит под именем поля:

```json
{"detail": "Check the highlighted fields", "errors": {"phone": "Use a US phone number, for example (212) 555-0123"}}
```

Правила полей: имя 2–100 символов, email в нижнем регистре и уникален, телефон — номер США
(10 цифр, код региона и код станции начинаются с 2–9), сохраняется в формате E.164: `+12125550123`.

## Тесты и линтер

```bash
pytest            # на SQLite в памяти, база не нужна
ruff check .
ruff format --check .
```

Прогон на PostgreSQL из Docker Compose. Тесты создают и удаляют таблицы, поэтому нужна
отдельная база, не рабочая:

```bash
docker compose up -d db
docker compose exec db psql -U signup -d signup -c "create database signup_test"
TEST_DATABASE_URL=postgresql+psycopg://signup:change-me@localhost:5432/signup_test pytest
```
