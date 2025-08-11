from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CatalogIn(BaseModel):
    name: str
    description: Optional[str] = None
    source_id: str
    source_name: str


class CatalogOut(CatalogIn):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
