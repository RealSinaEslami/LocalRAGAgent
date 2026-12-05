import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()
EMBEDDING_ARRAY_LENGTH = int(os.getenv(key="VECTOR_SIZE"))

class EmbeddingCreate(BaseModel):
    id: int = Field(..., description="Same ID which comes from database")
    text: str = Field(..., max_length=8192, description="Input text from database including all content, summary and title")
    array: list[float] = Field(..., min_length=EMBEDDING_ARRAY_LENGTH, max_length=EMBEDDING_ARRAY_LENGTH, description="Output of embedding model")
