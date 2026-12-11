import os

from dotenv import load_dotenv
from langchain_ollama import OllamaEmbeddings

load_dotenv()


def get_embeddings() -> OllamaEmbeddings:
    embeddings = OllamaEmbeddings(
        model=os.getenv("EMBEDDING_MODEL"),
        base_url=os.getenv("OLLAMA_BASE_URL")
    )

    return embeddings