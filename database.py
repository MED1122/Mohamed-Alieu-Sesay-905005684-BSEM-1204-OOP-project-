"""
database.py
Database connection and session management using SQLAlchemy ORM.
Uses PostgreSQL as the production database engine.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/social_media_db"
)

# pool_pre_ping avoids stale connection errors on long-lived deployments
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Dependency-injected DB session generator.
    Used with FastAPI's Depends(get_db) in route handlers so that
    each request gets its own session which is closed afterwards.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
