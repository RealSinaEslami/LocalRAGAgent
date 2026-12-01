from fastapi import FastAPI

from app.routers.document_router import doc_router

app = FastAPI()
app.include_router(doc_router)
