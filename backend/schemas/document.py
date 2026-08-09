from datetime import datetime

from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: str
    filename: str
    content_type: str
    subject: str | None = None
    unit: str | None = None
    status: str
    chunk_count: int
    upload_date: datetime


class DocumentUploadResponse(DocumentOut):
    pass
