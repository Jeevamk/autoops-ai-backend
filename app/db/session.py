
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

# engine manages the PostgreSQL connection
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True
)

# It create database session 
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# it provide session for api request and close it after request is completed
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
