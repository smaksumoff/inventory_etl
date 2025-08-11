from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from db.session import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    price = Column(Float, nullable=True)
    source_id = Column(String , nullable=False)
    source_name = Column(String , nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    catalog_id = Column(Integer, ForeignKey("catalogs.id", ondelete="SET NULL"), nullable=True)

    catalog = relationship("Catalog", back_populates="products")
