from fastapi import FastAPI, Depends
from db.session import Base, get_db, engine
from sqlalchemy import func
from sqlalchemy.orm import Session
from core.config import settings
from models.catalog import Catalog
from models.product import Product

app = FastAPI(title=settings.PROJECT_NAME, version=settings.PROJECT_VERSION)


@app.on_event("startup")
def on_startup():
    print("Tables registered with Base.metadata:", Base.metadata.tables.keys())
    Base.metadata.create_all(bind=engine)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/products/{catalog_id}")
def get_products_by_catalog(catalog_id: int, db: Session = Depends(get_db)):
    return db.query(Product).filter(Product.catalog_id == catalog_id).all()


@app.get("/products/top/{n}")
def get_top_n_products(n: int, db: Session = Depends(get_db)):
    return db.query(Product).order_by(Product.price.desc()).limit(n).all()


@app.get("/catalogs/product_counts")
def get_product_counts_per_catalog(db: Session = Depends(get_db)):
    return db.query(Catalog.name, Catalog.catalog_id, func.count(Product.product_id).label('product_count')) \
             .join(Product).group_by(Catalog.catalog_id).all()
