from pydantic import BaseModel, Field, field_validator
from uuid import UUID, uuid4
from typing import List
from datetime import datetime, timezone


class User(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    first_name: str
    last_name: str
    email: str
    password: str
    roles: List[str] = Field(default_factory=lambda: ["user"])
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime | None = None
    deleted_at: datetime | None = None
    account_status: bool = True
    image: str | None = None


class UserCreate(BaseModel):
    first_name: str
    last_name: str
    email: str
    password: str
    image: str | None = None


class UserUpdate(BaseModel):
    first_name: str
    last_name: str
    email: str
    password: str
    image: str | None = None


class UserPatch(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    password: str | None = None
    image: str | None = None

    @field_validator("first_name", "last_name", "email", "password")
    @classmethod
    def not_null(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class UserResponse(BaseModel):
    first_name: str
    last_name: str
    email: str
    roles: List[str]
    account_status: bool
    image: str | None = None


class UserLogin(BaseModel):
    email: str
    password: str
