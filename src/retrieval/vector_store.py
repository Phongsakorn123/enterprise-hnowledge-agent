
import os
import shutil
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_qdrant import (
    QdrantVectorStore,
    FastEmbedSparse,
    RetrievalMode,
)

from src.retrieval.embeddings import get_embeddings

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def get_storage_path() -> Path:
    return PROJECT_ROOT / os.getenv(
        "QDRANT_STORAGE_PATH",
        "./storage/qdrant"
    )


def get_sparse_embeddings() -> FastEmbedSparse:
    return FastEmbedSparse(
        model_name="Qdrant/bm25"
    )


def create_vector_store(
    chunks: list[Document],
) -> QdrantVectorStore:

    embeddings = get_embeddings()
    sparse_embeddings = get_sparse_embeddings()

    collection_name = os.getenv("QDRANT_COLLECTION")
    storage_path = get_storage_path()

    storage_path.mkdir(parents=True, exist_ok=True)

    vector_store = QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings,
        sparse_embedding=sparse_embeddings,
        retrieval_mode=RetrievalMode.HYBRID,
        vector_name="dense",
        sparse_vector_name="sparse",
        path=str(storage_path),
        collection_name=collection_name,
        force_recreate=True
    )

    return vector_store


def get_vector_store() -> QdrantVectorStore:

    embeddings = get_embeddings()
    sparse_embeddings = get_sparse_embeddings()

    collection_name = os.getenv("QDRANT_COLLECTION")
    storage_path = get_storage_path()

    vector_store = QdrantVectorStore.from_existing_collection(
        embedding=embeddings,
        sparse_embedding=sparse_embeddings,
        retrieval_mode=RetrievalMode.HYBRID,
        vector_name="dense",
        sparse_vector_name="sparse",
        collection_name=collection_name,
        path=str(storage_path)
    )

    return vector_store


def delete_vector_store():
    storage_path = get_storage_path()

    if not storage_path.exists():
        print("Vector Store does not exist.")
        return

    shutil.rmtree(storage_path)

    print("Vector Store deleted successfully!")
