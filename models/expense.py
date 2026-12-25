from pydantic import BaseModel
from datetime import datetime
from uuid import UUID

class Expanse(BaseModel):
    id: UUID
    title: str
    amount: float | int
    created_at: datetime
    updated_at: datetime
    created_by: UUID