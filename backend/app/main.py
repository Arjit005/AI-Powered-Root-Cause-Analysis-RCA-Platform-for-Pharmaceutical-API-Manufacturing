"""
Main FastAPI Application Entrypoint.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.routes import router
from backend.app.core.config import settings
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("pharma_rca")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME} in '{settings.APP_MODE}' mode...")
    from backend.app.database.session import check_db_connection, engine, Base
    import backend.app.models.investigation  # noqa: F401 - ensure models are registered
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized successfully.")
    except Exception as e:
        logger.warning(f"Database table initialization warning: {e}")
    from backend.app.api.routes import reconcile_orphaned_analysis_runs
    reconcile_orphaned_analysis_runs()
    db_res = check_db_connection()
    logger.info(f"Database status: {db_res}")
    yield

app = FastAPI(
    title=settings.APP_NAME,
    description="Enterprise AI-Powered Root Cause Analysis (RCA) Module for Pharmaceutical API Manufacturing",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS configuration - Exact production, project preview subdomains, and development origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_origin_regex=r"^https:\/\/([a-z0-9-]+\.)?pharma-rca-platform\.pages\.dev$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "Accept", "X-Requested-With"],
)

# Register routes
app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
