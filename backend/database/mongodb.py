"""
MongoDB connection.

Exposes `get_db()` as a FastAPI dependency. Routes never import MongoClient
directly — they take `db: Database = Depends(get_db)` so tests can swap in
mongomock via `app.dependency_overrides[get_db] = ...` without touching
route code at all.
"""

from functools import lru_cache

import certifi
from pymongo import MongoClient
from pymongo.database import Database

from config import settings


@lru_cache
def _get_client() -> MongoClient:
    return MongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000, tlsCAFile=certifi.where())


def get_db() -> Database:
    return _get_client()[settings.mongodb_db_name]


def ensure_indexes() -> None:
    """Call once at startup. Unique index on email is what makes duplicate
    registration a database-level guarantee, not just an app-level check."""
    db = get_db()
    db.users.create_index("email", unique=True)
    db.documents.create_index([("user_id", 1), ("upload_date", -1)])
    db.chat_history.create_index([("user_id", 1), ("timestamp", -1)])
