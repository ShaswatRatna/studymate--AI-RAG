"""
Standard response envelopes.

Every route returns one of these two shapes. The frontend can therefore
write a single response interceptor instead of special-casing each
endpoint. Use `success_response()` / the exceptions in exceptions.py
rather than constructing dicts by hand in route code.
"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class SuccessResponse(BaseModel, Generic[T]):
    success: bool = True
    data: T
    message: str | None = None


class ErrorDetail(BaseModel):
    code: str          # machine-readable, e.g. "NOT_FOUND", "VALIDATION_ERROR"
    message: str        # human-readable, safe to show in the UI
    details: Any | None = None  # optional structured extra info (e.g. field errors)


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail


def success_response(data: Any, message: str | None = None) -> dict:
    """Helper so routes don't hand-build the envelope dict."""
    return SuccessResponse(data=data, message=message).model_dump()
