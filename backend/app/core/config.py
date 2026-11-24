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
    # Read dynamically from environment variables
    DATABASE_URL: str = Field(
        default_factory=lambda: os.getenv("DATABASE_URL") or os.getenv("NEON_POSTGREYSQL_DATABASE") or ""
    )
    OFFLINE_DEMO_DATABASE_URL: str = "sqlite:///./demo.sqlite3"

    # AI Configuration (Groq - Mandatory Primary per Challenge Spec)
    GROQ_API_KEY: Optional[str] = None
    GROQ_PRIMARY_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_FALLBACK_MODEL: str = "llama-3.1-8b-instant"
    # Proven high-capability verified models on Groq for runtime capability negotiation:
    GROQ_VERIFIED_PRIMARY: str = "llama-3.3-70b-versatile"
    GROQ_VERIFIED_FALLBACK: str = "llama-3.1-8b-instant"

    # AI Configuration (OpenRouter - Optional Backup)
    OPENROUTER_API_KEY: Optional[str] = Field(
        default_factory=lambda: os.getenv("OPENROUTER_API_KEY") or os.getenv("OPEN_ROUTER_API_KEY")
    )
    OPENROUTER_FALLBACK_MODEL: str = "meta-llama/llama-3.3-70b-instruct:free"
    OPENROUTER_ALLOW_PAID_FALLBACK: bool = False

    # AI Configuration (Google Gemini - Additional Multi-Provider Fallback)
    GOOGLE_API_KEY: Optional[str] = Field(
        default_factory=lambda: os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    )
    GEMINI_FALLBACK_MODEL: str = "gemini-1.5-flash"

    # LLM Gateway Governance
    LLM_FALLBACK_ENABLED: bool = True
    LLM_MAX_ATTEMPTS: int = 3
    LLM_TIMEOUT_SECONDS: int = 60

    # Document Chunking Settings
    CHUNK_TARGET_TOKENS: int = 4000
    CHUNK_OVERLAP_TOKENS: int = 150
    MAX_DOCUMENT_PAGES: int = 30
    MAX_CHUNKS_PER_DOCUMENT: int = 30

    # Exact CORS Allowed Origins (Production Cloudflare Pages + Local Dev)
    CORS_ORIGINS: List[str] = [
        "https://pharma-rca-platform.pages.dev",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ]

    def get_cors_origins(self) -> List[str]:
        """Returns normalized list of exact allowed origins without wildcard regex."""
        if isinstance(self.CORS_ORIGINS, str):
            return [orig.strip() for orig in self.CORS_ORIGINS.split(",") if orig.strip()]
        return self.CORS_ORIGINS

    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()
