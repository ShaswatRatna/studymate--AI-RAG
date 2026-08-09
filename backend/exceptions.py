"""
Custom application exceptions + centralized handlers.

Routes should raise one of these — never build error JSON inline and
never let a raw Exception or HTTPException leak out unhandled. This is
what makes every error response consistent, regardless of which route or
phase (auth, upload, chat, RAG) raised it.

Usage in a route:

    from exceptions import NotFoundError
    ...
    if document is None:
        raise NotFoundError("Document not found")
"""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from schemas.common import ErrorDetail, ErrorResponse

logger = logging.getLogger("studymate")


class AppError(Exception):
    """Base class for all application-raised errors."""

    status_code: int = 500
    code: str = "INTERNAL_ERROR"

    def __init__(self, message: str, details: object | None = None):
        self.message = message
        self.details = details
        super().__init__(message)


class NotFoundError(AppError):
    status_code = 404
    code = "NOT_FOUND"


class UnauthorizedError(AppError):
    status_code = 401
    code = "UNAUTHORIZED"


class ForbiddenError(AppError):
    status_code = 403
    code = "FORBIDDEN"


class BadRequestError(AppError):
    status_code = 400
    code = "BAD_REQUEST"


class ConflictError(AppError):
    """e.g. registering an email that already exists."""

    status_code = 409
    code = "CONFLICT"


def _error_json(status_code: int, code: str, message: str, details: object | None = None) -> JSONResponse:
    body = ErrorResponse(error=ErrorDetail(code=code, message=message, details=details))
    return JSONResponse(status_code=status_code, content=body.model_dump())


def register_exception_handlers(app: FastAPI) -> None:
    """Call once from app.py. Keeps app.py free of handler bodies."""

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        logger.warning("%s: %s (%s %s)", exc.code, exc.message, request.method, request.url.path)
        return _error_json(exc.status_code, exc.code, exc.message, exc.details)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        # Pydantic gives rich field-level errors — surface them under `details`
        # rather than FastAPI's default raw format, so the shape matches every
        # other error response.
        return _error_json(422, "VALIDATION_ERROR", "Invalid request data", details=exc.errors())

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        # Anything not explicitly raised as AppError lands here. Log the full
        # exception for debugging but never leak internals (stack traces,
        # DB error text) to the client.
        logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
        return _error_json(500, "INTERNAL_ERROR", "Something went wrong. Please try again.")
