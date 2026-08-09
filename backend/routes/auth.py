from bson import ObjectId
from fastapi import APIRouter, Depends
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from database.mongodb import get_db
from database.models import UserInDB
from exceptions import ConflictError, UnauthorizedError
from schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut
from schemas.common import success_response
from utils.dependencies import get_current_user
from utils.security import create_access_token, hash_password, verify_password

router = APIRouter()


def _to_user_out(user: UserInDB) -> UserOut:
    return UserOut(id=user.id, name=user.name, email=user.email)


@router.post("/register")
def register(payload: RegisterRequest, db: Database = Depends(get_db)):
    try:
        result = db.users.insert_one(
            {
                "name": payload.name,
                "email": payload.email.lower(),
                "hashed_password": hash_password(payload.password),
            }
        )
    except DuplicateKeyError:
        raise ConflictError("An account with this email already exists")

    user = UserInDB(
        _id=str(result.inserted_id),
        name=payload.name,
        email=payload.email.lower(),
        hashed_password="",  # never echoed back
    )
    token = create_access_token(subject=str(result.inserted_id))
    return success_response(
        TokenResponse(access_token=token, user=_to_user_out(user)).model_dump(),
        message="Account created",
    )


@router.post("/login")
def login(payload: LoginRequest, db: Database = Depends(get_db)):
    raw_user = db.users.find_one({"email": payload.email.lower()})
    if raw_user is None or not verify_password(payload.password, raw_user["hashed_password"]):
        # Same error for "no such user" and "wrong password" — never reveal
        # which one it was, that's a user-enumeration leak.
        raise UnauthorizedError("Incorrect email or password")

    raw_user["_id"] = str(raw_user["_id"])
    user = UserInDB(**raw_user)
    token = create_access_token(subject=user.id)
    return success_response(TokenResponse(access_token=token, user=_to_user_out(user)).model_dump())


@router.get("/me")
def me(current_user: UserInDB = Depends(get_current_user)):
    return success_response(_to_user_out(current_user).model_dump())
