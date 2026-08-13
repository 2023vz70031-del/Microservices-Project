from fastapi import FastAPI, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# Database-per-service: Dedicated SQLite DB for User Service
SQLALCHEMY_DATABASE_URL = "sqlite:///./users.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class UserModel(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="User Service")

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
    if not db.query(UserModel).filter(UserModel.id == 1).first():
        db.add(UserModel(id=1, name="Alice", email="alice@example.com"))
        db.commit()
    db.close()

@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        return {"error": "User not found"}
    return {"id": user.id, "name": user.name, "email": user.email}