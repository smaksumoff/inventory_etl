from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ProductIn(BaseModel):
    name: str
    description: Optional[str] = None
    price: Optional[float] = None
    catalog_id: Optional[int] = None
    source_id: str
    source_name: str


class ProductOut(ProductIn):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
