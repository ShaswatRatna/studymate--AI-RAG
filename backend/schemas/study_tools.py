from pydantic import BaseModel, Field


class SummarizeRequest(BaseModel):
    document_ids: list[str] = Field(min_length=1)
    topic: str = ""


class QuizRequest(BaseModel):
    document_ids: list[str] = Field(min_length=1)
    topic: str = ""
    num_questions: int = Field(default=10, ge=1, le=30)


class FlashcardRequest(BaseModel):
    document_ids: list[str] = Field(min_length=1)
    topic: str = ""
    num_cards: int = Field(default=10, ge=1, le=30)


class StudyToolResponse(BaseModel):
    content: str
