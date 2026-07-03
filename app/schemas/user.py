"""Pydantic v2 request/response schemas for users."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    """Payload accepted by POST /users."""

    email: EmailStr = Field(..., description="Unique email address for the new user")
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="Plaintext password; will be hashed before storage",
    )


class UserRead(BaseModel):
    """Payload returned by user endpoints.

    Intentionally omits `hashed_password` so it can never be exposed via the API.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    created_at: datetime
