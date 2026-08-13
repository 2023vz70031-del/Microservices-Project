from fastapi import FastAPI, Depends
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# Database-per-service: Dedicated SQLite DB for Product Service
SQLALCHEMY_DATABASE_URL = "sqlite:///./products.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    price = Column(Float)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Product Service")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Auto-populate seed data on application startup
@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    if not db.query(ProductModel).filter(ProductModel.id == 101).first():
        db.add(ProductModel(id=101, name="MacBook Pro", price=1200.00))
        db.commit()
    db.close()

@app.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
    if not product:
        return {"error": "Product not found"}
    return {"id": product.id, "name": product.name, "price": product.price}