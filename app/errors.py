from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

_GENERIC_MESSAGES = {
    "missing": "This field is required",
    "string_type": "This field must be text",
}

_FIELD_MESSAGES = {
    "email": "Enter a valid email address, for example name@example.com",
    "phone": "Use a US phone number, for example (212) 555-0123",
}


def _message(field: str, error: dict) -> str:
    error_type = error["type"]
    if error_type in _GENERIC_MESSAGES:
        return _GENERIC_MESSAGES[error_type]
    if error_type == "value_error" and field != "email":
        # Сообщения из наших валидаторов: убираем служебный префикс Pydantic.
        return error["msg"].removeprefix("Value error, ")
    return _FIELD_MESSAGES.get(field, error["msg"])


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Отдаёт 422 в виде {"detail": ..., "errors": {"поле": "сообщение"}}.

    Плоский словарь удобен фронтенду: сообщение сразу выводится под нужным полем.
    """
    errors: dict[str, str] = {}
    for error in exc.errors():
        loc = error.get("loc", ())
        if len(loc) >= 2 and loc[0] == "body" and isinstance(loc[1], str):
            field = loc[1]
            errors.setdefault(field, _message(field, error))
    detail = "Check the highlighted fields" if errors else "Request body must be valid JSON"
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": detail, "errors": errors},
    )
