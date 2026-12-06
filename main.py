from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.routers.document_router import doc_router
from app.routers.embedding_router import emb_router
from app.routers.retrieve_router import ret_router

static_dir = Path(__file__).resolve().parent / "app" / "static"

app = FastAPI()
app.include_router(doc_router)
app.include_router(emb_router)
app.include_router(ret_router)
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(static_dir / "index.html")
