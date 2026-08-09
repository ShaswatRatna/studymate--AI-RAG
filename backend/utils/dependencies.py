"""
Shared FastAPI dependencies for protected routes.

`get_current_user` is what every protected endpoint (upload, chat, study
tools) depends on. It's the single place that decides what "authenticated"
means — routes never touch the JWT or the users collection directly.
"""

from fastapi import Depends, Header
from jose import JWTError
from pymongo.database import Database

from database.mongodb import get_db
from database.models import UserInDB
from exceptions import UnauthorizedError
from utils.security import decode_access_token


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Database = Depends(get_db),
) -> UserInDB:
    if authorization is None or not authorization.startswith("Bearer "):
        raise UnauthorizedError("Missing or malformed Authorization header")

    token = authorization.removeprefix("Bearer ").strip()
    try:
        user_id = decode_access_token(token)
    except JWTError:
        raise UnauthorizedError("Invalid or expired token")

    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        raw_user = db.users.find_one({"_id": ObjectId(user_id)})
    except InvalidId:
        raw_user = None

    if raw_user is None:
        raise UnauthorizedError("User for this token no longer exists")

    raw_user["_id"] = str(raw_user["_id"])
    return UserInDB(**raw_user)
