import re
import uuid
from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field

from app.phone import to_us_e164


def _clean_name(value: str) -> str:
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) < 2:
        raise ValueError("Enter your full name, at least 2 characters")
    if len(value) > 100:
        raise ValueError("Full name must be 100 characters or fewer")
    return value


FullName = Annotated[str, AfterValidator(_clean_name)]
LowerEmail = Annotated[EmailStr, Field(max_length=255), AfterValidator(str.lower)]
UsPhone = Annotated[str, Field(max_length=30), AfterValidator(to_us_e164)]


class RegistrationCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    full_name: FullName
    email: LowerEmail
    phone: UsPhone


class RegistrationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    email: str
    phone: str
    created_at: datetime
