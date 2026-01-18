import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from cardstack.core.models import Base
from dotenv import load_dotenv

load_dotenv()

# Default to local sqlite if not provided
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///cardstack.db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db() -> Session:
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()
