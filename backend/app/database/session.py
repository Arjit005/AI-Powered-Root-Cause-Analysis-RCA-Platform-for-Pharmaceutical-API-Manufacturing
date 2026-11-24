"""
Database Session and Engine Management.
Supports Neon PostgreSQL in normal mode and SQLite in offline demonstration mode.
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from backend.app.core.config import settings
import logging

import os

logger = logging.getLogger(__name__)

Base = declarative_base()

def get_engine():
    db_url = settings.DATABASE_URL or os.getenv("DATABASE_URL") or os.getenv("NEON_POSTGREYSQL_DATABASE") or ""
    if settings.APP_MODE == "offline_demo" or not db_url:
        logger.info(f"Initializing SQLite database for offline demo mode: {settings.OFFLINE_DEMO_DATABASE_URL}")
        return create_engine(
            settings.OFFLINE_DEMO_DATABASE_URL,
            connect_args={"check_same_thread": False}
        )
    else:
        logger.info("Initializing Neon PostgreSQL connection pool...")
        if db_url.startswith("postgres://"):
            db_url = db_url.replace("postgres://", "postgresql+psycopg2://", 1)
        elif db_url.startswith("postgresql://") and not db_url.startswith("postgresql+psycopg2://"):
            db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)
        return create_engine(
            db_url,
            pool_pre_ping=True,
            pool_recycle=300
        )

engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def check_db_connection() -> dict:
    """Verifies database connectivity safely without exposing secrets."""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1")).scalar()
            return {
                "status": "connected" if result == 1 else "unexpected_result",
                "mode": settings.APP_MODE,
                "dialect": engine.dialect.name
            }
    except Exception as e:
        logger.error(f"Database connection failure: {str(e)}")
        return {
            "status": "disconnected",
            "mode": settings.APP_MODE,
            "error": str(e)
        }
