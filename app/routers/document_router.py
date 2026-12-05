import logging
from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.schemas.document_schema import DocumentCreate
from app.database.document_database import Documents, get_db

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

@doc_router.get("/get_doc/{doc_id}")
def load_document(doc_id: int, db: Session = Depends(get_db)):
    old_doc = db.get(Documents, doc_id)

    if old_doc is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Document not found."
        )
    return(
        {
            "id": old_doc.id,
            "title": old_doc.title,
            "content": old_doc.content,
            "summary": old_doc.summary,
            "date": old_doc.date.strftime("%Y/%m/%d - %H:%M"),
        }
    )

@doc_router.delete("/delete_doc/{doc_id}")
def delete_document(doc_id: int, db: Session = Depends(get_db)):
    try:
        del_doc = db.get(Documents, doc_id)

        if del_doc is None:
            raise HTTPException(
                status_code = status.HTTP_404_NOT_FOUND,
                detail = "Document not found."
            )

        db.delete(del_doc)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Failed to delete document.", doc_id)
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Could not delete the document"
        )

@doc_router.put("/update_doc/{doc_id}")
def update_doument(doc_id: int, document: DocumentCreate, db: Session = Depends(get_db)):
    try:
        upd_doc = db.get(Documents, doc_id)

        if upd_doc is None:
            raise HTTPException(
                status_code = status.HTTP_404_NOT_FOUND,
                detail = "Document not found."
            )

        upd_doc.title = document.title
        upd_doc.content = document.content
        upd_doc.summary = document.summary

        db.commit()
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Failed to update document", doc_id)
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Could not update the document."
        )

    return({"id": doc_id})
