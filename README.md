# Local RAG Agent

A local document manager and semantic search app with a Persian web UI. FastAPI serves the app, SQLite stores documents through SQLAlchemy, and Qdrant indexes embeddings from [heydariAI/persian-embeddings](https://huggingface.co/heydariAI/persian-embeddings).

## Quick start

Install Python 3.10 or later and run Docker Desktop with Docker Compose. From the project root in PowerShell, create a virtual environment and install the dependencies.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt uvicorn
```

Create a `.env` file using [env.example](env.example) as a template.

```dotenv
QDRANT_URL=http://127.0.0.1:6333
VECTOR_SIZE=1024
EMBEDDING_MODEL_PATH=./model-cache
```

Start Qdrant and the app.

```powershell
docker compose up -d qdrant
.\venv\Scripts\python.exe -m uvicorn main:app --reload
```

The first startup downloads the embedding model if it is missing from the cache. Open the [web UI](http://127.0.0.1:8000/), add a document with indexing enabled, then search for it in your own words. Interactive API docs are available at [`/docs`](http://127.0.0.1:8000/docs).
