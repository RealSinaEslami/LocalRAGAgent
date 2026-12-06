from fastapi import APIRouter, status, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database.document_database import Documents, get_db
from app.schemas.retrive_schema import RetrieveDocument, RetrievedDocumentInfo
from app.services.load_qdrant import search_vectors
from app.services.make_embedding import embed_text

ret_router = APIRouter()

@ret_router.post("/search_docs/", response_model=list[RetrievedDocumentInfo])
def search_docs(request: RetrieveDocument, db: Session = Depends(get_db)) -> list[RetrievedDocumentInfo]:
    query_vector = embed_text(request.input_text)
    num_docs = request.limit
    points = search_vectors(query_vector, limit=num_docs)

    results = []
    for point in points:
        doc = db.get(Documents, point.id)
        if doc is None:
            continue

        results.append(RetrievedDocumentInfo(
            doc_id = doc.id,
            title = doc.title,
            content = doc.content,
            score = point.score
        ))

    return(results)
