"""
Centralized application configuration.

Every setting the app needs is declared here and loaded from environment
variables (via a .env file in development). No module elsewhere should call
os.environ directly — import `settings` from this file instead. This keeps
config changes (new provider, new DB, new port) to a single file.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App metadata ---
    app_name: str = "StudyMate AI"
    environment: Literal["development", "production", "test"] = "development"
    debug: bool = True

    # --- Server ---
    host: str = "0.0.0.0"
    port: int = 8000

    # --- Auth (wired up in Phase 3) ---
    jwt_secret_key: str = Field(default="change-me-in-env")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours

    # --- Database (wired up in Phase 3) ---
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "studymate_ai"

    # --- LLM providers (wired up in Phase 5) ---
    openai_api_key: str | None = None
    gemini_api_key: str | None = None
    llm_provider: Literal["openai", "gemini", "llama"] = "openai"

    # --- Embeddings / Vector store (wired up in Phase 5-6) ---
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    vector_store_provider: Literal["faiss", "chroma"] = "faiss"
    vector_store_path: str = "./vectorstore"

    # --- Uploads ---
    upload_dir: str = "./documents"
    max_upload_size_mb: int = 25

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton — import this, not Settings() directly."""
    return Settings()


settings = get_settings()
