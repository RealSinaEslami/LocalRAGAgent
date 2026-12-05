import os
from dotenv import load_dotenv

from qdrant_client import QdrantClient
from qdrant_client.http.models import PointIdsList
from qdrant_client.http.models import Distance, VectorParams, PointStruct

load_dotenv()

QDRANT_URL = str(os.getenv("QDRANT_URL"))
VECTOR_SIZE = int(os.getenv("VECTOR_SIZE"))
COLLECTION_NAME = "vector_database"

# Initializing Qdrant client using Docker container
client = QdrantClient(url=QDRANT_URL)

# This function makes sure the collection exists
def collection_exists(vector_size: int = VECTOR_SIZE) -> None:
    # It will return True if collection with "vector_database" name exist
    if client.collection_exists(collection_name=COLLECTION_NAME):
        return(None)

    client.create_collection(
        collection_name="vector_database",
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE)
        )

def save_document_vector(doc_id: int, vectors: list[float]) -> None:
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[PointStruct(id=doc_id, vector=vectors, payload={"doc_id": doc_id})],
        wait=True
    )

def load_document_vector(doc_id: int) -> list[float] | None:
    points = client.retrieve(
        collection_name=COLLECTION_NAME,
        ids=[doc_id],
        with_payload=False,
        with_vectors=True
    )

    if not points:
        return(None)

    return(points[0].vector)

def delete_document_vector(doc_id: int) -> None:
    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=PointIdsList(points=[doc_id]),
        wait=True
    )
