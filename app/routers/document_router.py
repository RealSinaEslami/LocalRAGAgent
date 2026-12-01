import logging
from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.schemas.document_schema import DocumentCreate
from app.database.document_databas import Documents, get_db

logger = logging.getLogger(__name__)

doc_router = APIRouter()

@doc_router.post("/post_doc")
def create_document(document: DocumentCreate, db: Session = Depends(get_db)):
    new_doc = Documents(
        title = document.title,
        content = document.content,
        summary = document.summary,
    )

    try:
        db.add(new_doc)
        db.flush()
        doc_id = new_doc.id
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        logger.exception(f"Failed to save document {str(status.HTTP_500_INTERNAL_SERVER_ERROR)}")
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = f"Could not save the document"
        )

    return {"id": doc_id}
