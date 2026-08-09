from pymongo.database import Database
from fastapi import APIRouter, Depends

from database.mongodb import get_db
from database.models import ChatMessageInDB, UserInDB
from rag.pipeline import answer_question
from schemas.chat import ChatHistoryItem, ChatRequest, ChatResponse
from schemas.common import success_response
from utils.dependencies import get_current_user

router = APIRouter()


@router.post("/")
def ask_question(
    payload: ChatRequest,
    current_user: UserInDB = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    result = answer_question(
        question=payload.question,
        user_id=current_user.id,
        document_ids=payload.document_ids,
        difficulty=payload.difficulty,
    )

    record = ChatMessageInDB(
        user_id=current_user.id,
        document_ids=payload.document_ids or [],
        question=payload.question,
        answer=result.answer,
        sources=result.sources,
    )
    db.chat_history.insert_one(record.model_dump(by_alias=True, exclude={"id"}))

    response = ChatResponse(question=payload.question, answer=result.answer, sources=result.sources)
    return success_response(response.model_dump())


@router.get("/history")
def get_history(
    limit: int = 50,
    current_user: UserInDB = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    items = []
    cursor = db.chat_history.find({"user_id": current_user.id}).sort("timestamp", -1).limit(limit)
    for raw in cursor:
        raw["_id"] = str(raw["_id"])
        msg = ChatMessageInDB(**raw)
        items.append(
            ChatHistoryItem(
                id=msg.id, question=msg.question, answer=msg.answer, sources=msg.sources, timestamp=msg.timestamp
            ).model_dump()
        )
    return success_response(items)
