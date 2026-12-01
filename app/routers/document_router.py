from fastapi import APIRouter, status, Depends
from sqlalchemy.orm import Session

from app.schemas.document_schema import DocumentCreate
from app.database.document_databas import Documents, get_db

doc_router = APIRouter(prefix="/documents", tags=["documents"])

@doc_router.post("/documents")
def create_document(document: DocumentCreate, db: Session = Depends(get_db)):
    new_doc = Documents(
        title = document.title,
        content = document.content,
        summary = document.summary,
    )

    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)

    return {"id": new_doc.id}
