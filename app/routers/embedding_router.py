import os
from dotenv import load_dotenv

from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.document_database import Documents, get_db

from app.services.make_embedding import embed_text
from app.services.load_qdrant import collection_exists, save_document_vector, load_document_vector, delete_document_vector

emb_router = APIRouter()

@emb_router.post("/post_embedding/{doc_id}")
def create_embedding(doc_id: int, db: Session = Depends(get_db)):
    doc = db.get(Documents, doc_id)

    if doc is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Document not found for embedding."
        )

    vector = embed_text(doc.content)
    collection_exists(vector_size=len(vector))
    save_document_vector(doc_id, vector)

    return({"doc_id": doc_id, "vector_size": len(vector)})

@emb_router.get("/get_embedding/{doc_id}")
def get_embedding(doc_id: int, db: Session = Depends(get_db)):
    doc = db.get(Documents, doc_id)

    if doc is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Document not found."
        )

    vector = load_document_vector(doc_id)

    if vector is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Embedding for document not found. Please make embedding first."
        )

    return({"doc_id": doc_id, "vector": vector})

@emb_router.delete("/delete_embedding/{doc_id}")
def delete_embedding(doc_id: int, db: Session = Depends(get_db)):
    doc = db.get(Documents, doc_id)
    vector = load_document_vector(doc_id)

    if doc is None or vector is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Embedding already deleted."
        )

    delete_document_vector(doc_id)
    return({"doc_id": doc_id, "detail": "Embedding vector deleted successfuly."})

@emb_router.put("/update_embedding/{doc_id}")
def update_embedding(doc_id: int, db: Session = Depends(get_db)):
    doc = db.get(Documents, doc_id)

    if doc is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Embedding already deleted."
        )

    if load_document_vector(doc_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Embedding not found.",
        )

    new_vector = embed_text(doc.content)
    save_document_vector(doc_id, new_vector)

    return({"doc_id": doc_id, "vector_size": len(new_vector)})
