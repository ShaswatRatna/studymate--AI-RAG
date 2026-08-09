from fastapi import APIRouter, Depends

from database.models import UserInDB
from rag import study_tools
from schemas.common import success_response
from schemas.study_tools import FlashcardRequest, QuizRequest, StudyToolResponse, SummarizeRequest
from utils.dependencies import get_current_user

router = APIRouter()


@router.post("/summarize")
def summarize(payload: SummarizeRequest, current_user: UserInDB = Depends(get_current_user)):
    result = study_tools.summarize(current_user.id, payload.document_ids, payload.topic)
    return success_response(StudyToolResponse(content=result.content).model_dump())


@router.post("/quiz")
def quiz(payload: QuizRequest, current_user: UserInDB = Depends(get_current_user)):
    result = study_tools.generate_quiz(
        current_user.id, payload.document_ids, payload.topic, payload.num_questions
    )
    return success_response(StudyToolResponse(content=result.content).model_dump())


@router.post("/flashcards")
def flashcards(payload: FlashcardRequest, current_user: UserInDB = Depends(get_current_user)):
    result = study_tools.generate_flashcards(
        current_user.id, payload.document_ids, payload.topic, payload.num_cards
    )
    return success_response(StudyToolResponse(content=result.content).model_dump())
