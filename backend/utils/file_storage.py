"""
Handles writing an uploaded file to disk. Kept separate from routes/upload.py
so the storage strategy (local disk today, S3 tomorrow) can change without
touching route logic.
"""

import uuid
from pathlib import Path

from fastapi import UploadFile

from config import settings
from rag.loader import SUPPORTED_EXTENSIONS
from exceptions import BadRequestError


def save_upload(user_id: str, upload_file: UploadFile) -> tuple[str, str]:
    """Returns (saved_file_path, generated_document_id). Validates
    extension and enforces the max upload size from settings."""
    suffix = Path(upload_file.filename or "").suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise BadRequestError(
            f"Unsupported file type '{suffix}'. Allowed: {sorted(SUPPORTED_EXTENSIONS)}"
        )

    user_dir = Path(settings.upload_dir) / user_id
    user_dir.mkdir(parents=True, exist_ok=True)

    document_id = uuid.uuid4().hex
    dest_path = user_dir / f"{document_id}{suffix}"

    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    written = 0
    with dest_path.open("wb") as out_file:
        while chunk := upload_file.file.read(1024 * 1024):
            written += len(chunk)
            if written > max_bytes:
                out_file.close()
                dest_path.unlink(missing_ok=True)
                raise BadRequestError(
                    f"File exceeds the {settings.max_upload_size_mb}MB upload limit"
                )
            out_file.write(chunk)

    return str(dest_path), document_id
