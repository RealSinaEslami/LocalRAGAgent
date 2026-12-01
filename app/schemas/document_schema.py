from pydantic import BaseModel, Field

class DocumentCreate(BaseModel):
    title: str = Field(..., max_length=128, description="Title of the document")
    content: str = Field(..., max_length=4096, description="Content of the document")
    summary: str| None = Field(default=None, max_length=512, description="Summary of the document")
