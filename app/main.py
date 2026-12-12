from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.api import registrations
from app.errors import validation_error_handler


def create_app() -> FastAPI:
    app = FastAPI(title="Event Sign-Up")
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.include_router(registrations.router)

    @app.get("/health", tags=["service"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
