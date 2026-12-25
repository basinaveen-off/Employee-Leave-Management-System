
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from environment variables")

engine = create_engine(DATABASE_URL)

# mysql database URL



# Create database engine
engine = create_engine(
    DATABASE_URL
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Create database session
SessionLocal = sessionmaker(bind=engine)

# Base class for database models
Base = declarative_base()
