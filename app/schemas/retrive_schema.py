from pydantic import BaseModel, Field

class RetrieveDocument(BaseModel):
    input_text: str = Field(..., max_length=4096, description="Input text for similarity search (Vector Search)")

class RetrievedDocumentInfo(BaseModel):
    doc_id: int
    title: str
    content: str
    score: float
