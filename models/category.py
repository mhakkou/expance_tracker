from pydantic import BaseModel
from uuid import UUID

class Category(BaseModel):
    id: UUID
    title: str
    description: str