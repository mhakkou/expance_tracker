from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator
from uuid import UUID, uuid4


class Category(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    title: str
    description: str | None = None
    created_by: UUID
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime | None = None


class CategoryCreate(BaseModel):
    title: str
    description: str | None = None


class CategoryUpdate(BaseModel):
    title: str | None = None
    description: str | None = None

    @field_validator("title")
    @classmethod
    def title_not_null(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Title cannot be null")
        return value
