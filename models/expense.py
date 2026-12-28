from datetime import datetime, timezone, date
from decimal import Decimal
from pydantic import BaseModel, field_validator, Field
from uuid import UUID, uuid4

class Expense(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    title: str
    amount: Decimal
    description: str | None = None
    spent_at: date = Field(default_factory=date.today)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime  | None = None
    created_by: UUID
    category: UUID

class ExpenseCreate(BaseModel):
    title: str
    amount: Decimal = Field(gt=0)
    description: str | None = None
    spent_at: date = Field(default_factory=date.today)
    category: UUID

class ExpenseUpdate(BaseModel):
    title: str | None = None
    amount: Decimal | None = Field(default=None, gt=0)
    description: str | None = None
    spent_at: date
    category: UUID | None = None

    @field_validator("title")
    @classmethod
    def title_not_null(cls, val: str | None) -> str:
        if val is None:
            raise ValueError("Title can not be null !")
        return val

    @field_validator("amount")
    @classmethod
    def amount_not_null(cls, val: Decimal | None) -> Decimal:
        if val is None:
            raise ValueError("Amount can not be null !")
        return val

    @field_validator("category")
    @classmethod
    def category_not_null(cls, val: UUID | None):
        if val is None:
            raise ValueError("Category is required !")

        return val


