"""
Document models — the shape of what's actually stored in MongoDB.

These are intentionally separate from schemas/*.py (the API's request/
response shapes). A UserInDB has `hashed_password`; a UserOut (in
schemas/auth.py) never does. Routes must never return one of these
models directly — always map to the matching *Out schema first.
"""

from datetime import datetime, timezone

from pydantic import BaseModel, Field


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class UserInDB(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    name: str
    email: str
    hashed_password: str
    created_at: datetime = Field(default_factory=_utcnow)

    model_config = {"populate_by_name": True}


class DocumentInDB(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    user_id: str
    filename: str
    content_type: str
    subject: str | None = None
    unit: str | None = None
    status: str = "processing"  # processing -> ready -> failed
    chunk_count: int = 0
    upload_date: datetime = Field(default_factory=_utcnow)

    model_config = {"populate_by_name": True}


class ChatMessageInDB(BaseModel):
    id: str | None = Field(default=None, alias="_id")
    user_id: str
    document_ids: list[str] = Field(default_factory=list)
    question: str
    answer: str
    sources: list[dict] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=_utcnow)

    model_config = {"populate_by_name": True}
