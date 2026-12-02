import os
from dotenv import load_dotenv

from sentence_transformers import SentenceTransformer

load_dotenv()
EMBEDDING_MODEL_PATH = str(os.getenv("EMBEDDING_MODEL_PATH"))

model = SentenceTransformer('heydariAI/persian-embeddings', cache_folder=EMBEDDING_MODEL_PATH)
def embed_text(text: str) -> list[float]:
    return model.encode(text).tolist()
