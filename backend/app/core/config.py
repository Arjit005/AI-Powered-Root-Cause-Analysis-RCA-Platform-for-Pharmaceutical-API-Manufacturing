"""
Centralized Configuration Settings for Pharmaceutical RCA Platform.
"""
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field
import os

class Settings(BaseSettings):
    APP_NAME: str = "PharmaAI Root Cause Analysis (RCA)"
    APP_ENV: str = "development"
    APP_MODE: str = "normal"  # 'normal' (Neon PostgreSQL) or 'offline_demo' (SQLite)
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    # Database URLs
    # Neon PostgreSQL verified connection string
    DATABASE_URL: str = Field(
        default="postgresql+psycopg2://neondb_owner:npg_dzlL2BjIZ7tD@ep-lucky-scene-bd4u2eh5-pooler.c-8.us-east-2.aws.neon.tech/neondb?sslmode=require"
    )
    OFFLINE_DEMO_DATABASE_URL: str = "sqlite:///./demo.sqlite3"

    # AI Configuration (Groq)
    GROQ_API_KEY: Optional[str] = None
    GROQ_PRIMARY_MODEL: str = "openai/gpt-oss-20b"
    GROQ_FALLBACK_MODEL: str = "openai/gpt-oss-120b"
    # Proven high-capability verified models on Groq for runtime capability negotiation:
    GROQ_VERIFIED_PRIMARY: str = "llama-3.3-70b-versatile"
    GROQ_VERIFIED_FALLBACK: str = "llama-3.1-8b-instant"

    # AI Configuration (OpenRouter - Optional Backup)
    OPENROUTER_API_KEY: Optional[str] = None
    OPENROUTER_FALLBACK_MODEL: str = "meta-llama/llama-3.3-70b-instruct:free"
    OPENROUTER_ALLOW_PAID_FALLBACK: bool = False

    # LLM Gateway Governance
    LLM_FALLBACK_ENABLED: bool = True
    LLM_MAX_ATTEMPTS: int = 3
    LLM_TIMEOUT_SECONDS: int = 60

    # Document Chunking Settings
    CHUNK_TARGET_TOKENS: int = 4000
    CHUNK_OVERLAP_TOKENS: int = 150
    MAX_DOCUMENT_PAGES: int = 30
    MAX_CHUNKS_PER_DOCUMENT: int = 30

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000"
    ]

    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()
