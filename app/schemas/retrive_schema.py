from pydantic import BaseModel, Field

class RetrieveDocument(BaseModel):
    input_text: str = Field(..., max_length=4096, description="Input text for similarity search (Vector Search)")
    limit: int = Field(default=3, description="Number of documents for retreival")

class RetrievedDocumentInfo(BaseModel):
    doc_id: int
    title: str
    content: str
    score: float
