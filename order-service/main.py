from fastapi import FastAPI, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
import httpx
import os

# Database-per-service: Dedicated SQLite DB for Order Service
SQLALCHEMY_DATABASE_URL = "sqlite:///./orders.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class OrderModel(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    product_id = Column(Integer)
    status = Column(String)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Order Service")

# Inter-service URLs with default fallback to localhost
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://127.0.0.1:8001")
PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://127.0.0.1:8002")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/orders/")
async def create_order(user_id: int, product_id: int, db: Session = Depends(get_db)):
    # Asynchronous REST communication to fetch external data from other microservices
    async with httpx.AsyncClient() as client:
        user_response = await client.get(f"{USER_SERVICE_URL}/users/{user_id}")
        product_response = await client.get(f"{PRODUCT_SERVICE_URL}/products/{product_id}")

    if user_response.status_code != 200 or "error" in user_response.json():
        return {"error": "Invalid User ID"}
    if product_response.status_code != 200 or "error" in product_response.json():
        return {"error": "Invalid Product ID"}

    # Save created order locally into orders.db
    new_order = OrderModel(user_id=user_id, product_id=product_id, status="PLACED")
    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    return {
        "order_id": new_order.id,
        "status": new_order.status,
        "user_details": user_response.json(),
        "product_details": product_response.json()
    }