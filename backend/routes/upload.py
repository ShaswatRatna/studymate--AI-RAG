import logging

from bson import ObjectId
from fastapi import APIRouter, Depends, UploadFile
from pymongo.database import Database

from database.mongodb import get_db
from database.models import DocumentInDB, UserInDB
from exceptions import NotFoundError
from rag.pipeline import ingest_document
from schemas.common import success_response
from schemas.document import DocumentOut
from utils.dependencies import get_current_user
from utils.file_storage import save_upload

router = APIRouter()
logger = logging.getLogger("studymate")


def _to_out(doc: DocumentInDB) -> DocumentOut:
    return DocumentOut(
        id=doc.id,
        filename=doc.filename,
        content_type=doc.content_type,
        subject=doc.subject,
        unit=doc.unit,
        status=doc.status,
        chunk_count=doc.chunk_count,
        upload_date=doc.upload_date,
    )


@router.post("/")
def upload_document(
    file: UploadFile,
    subject: str | None = None,
    unit: str | None = None,
    current_user: UserInDB = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    file_path, document_id = save_upload(current_user.id, file)

    record = DocumentInDB(
        user_id=current_user.id,
        filename=file.filename,
        content_type=file.content_type or "application/octet-stream",
        subject=subject,
        unit=unit,
        status="processing",
    )
    insert_result = db.documents.insert_one(record.model_dump(by_alias=True, exclude={"id"}))
    mongo_id = str(insert_result.inserted_id)

    # Ingestion runs synchronously here for simplicity and to keep this
    # example testable end-to-end. In production this should be pushed to
    # a background worker (Celery/RQ) so upload requests return instantly
    # for large PDFs.
    try:
        result = ingest_document(file_path, current_user.id, mongo_id, file.filename)
        db.documents.update_one(
            {"_id": ObjectId(mongo_id)},
            {"$set": {"status": "ready", "chunk_count": result.chunk_count}},
        )
    except Exception:
        logger.exception("Ingestion failed for document %s", mongo_id)
        db.documents.update_one({"_id": ObjectId(mongo_id)}, {"$set": {"status": "failed"}})
        raise

    raw = db.documents.find_one({"_id": ObjectId(mongo_id)})
    raw["_id"] = str(raw["_id"])
    return success_response(_to_out(DocumentInDB(**raw)).model_dump(), message="Document uploaded and processed")


@router.get("/")
def list_documents(current_user: UserInDB = Depends(get_current_user), db: Database = Depends(get_db)):
    docs = []
    for raw in db.documents.find({"user_id": current_user.id}).sort("upload_date", -1):
        raw["_id"] = str(raw["_id"])
        docs.append(_to_out(DocumentInDB(**raw)).model_dump())
    return success_response(docs)


@router.get("/{document_id}")
def get_document(
    document_id: str,
    current_user: UserInDB = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    raw = db.documents.find_one({"_id": ObjectId(document_id), "user_id": current_user.id})
    if raw is None:
        raise NotFoundError("Document not found")
    raw["_id"] = str(raw["_id"])
    return success_response(_to_out(DocumentInDB(**raw)).model_dump())


@router.delete("/{document_id}")
def delete_document(
    document_id: str,
    current_user: UserInDB = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    result = db.documents.delete_one({"_id": ObjectId(document_id), "user_id": current_user.id})
    if result.deleted_count == 0:
        raise NotFoundError("Document not found")
    return success_response({"deleted": True}, message="Document deleted")
