"""
StudyMate AI — FastAPI entrypoint.

Full application: health check, CORS for the React frontend, centralized
error handling, and every router (auth, documents, chat, study tools)
mounted under /api/*.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from exceptions import register_exception_handlers
from routes import auth, chat, study_tools, upload

logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("studymate")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("%s starting in '%s' mode", settings.app_name, settings.environment)
    if settings.environment != "test":
        try:
            from database.mongodb import ensure_indexes

            ensure_indexes()
            logger.info("MongoDB indexes ensured")
        except Exception as exc:  # pragma: no cover - depends on external Mongo
            logger.warning("Could not ensure MongoDB indexes at startup: %s", exc)
    yield
    logger.info("%s shutting down", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    description="RAG-based academic assistant for students.",
    version="1.0.0",
    lifespan=lifespan,
)

# Frontend (React dev server) calls the API cross-origin during development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(upload.router, prefix="/api/documents", tags=["documents"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(study_tools.router, prefix="/api/study-tools", tags=["study-tools"])


@app.get("/", tags=["health"])
def root() -> dict:
    return {"service": settings.app_name, "status": "running"}


@app.get("/health", tags=["health"])
def health_check() -> dict:
    """Used by Docker/uptime checks and by tests/test_health.py."""
    return {"status": "ok", "environment": settings.environment}
