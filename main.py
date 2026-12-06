from fastapi import FastAPI

from app.routers.document_router import doc_router
from app.routers.embedding_router import emb_router
from app.routers.retrieve_router import ret_router

app = FastAPI()
app.include_router(doc_router)
app.include_router(emb_router)
app.include_router(ret_router)
