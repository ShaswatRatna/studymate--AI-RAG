from datetime import datetime

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    document_ids: list[str] | None = None
    difficulty: str = Field(default="intermediate", pattern="^(beginner|intermediate|advanced)$")


class SourceOut(BaseModel):
    filename: str
    page: int | None = None
    score: float


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceOut]


class ChatHistoryItem(BaseModel):
    id: str
    question: str
    answer: str
    sources: list[dict]
    timestamp: datetime
