
import os

from dotenv import load_dotenv
from langchain_qdrant import QdrantVectorStore
from qdrant_client import models

load_dotenv()


def get_retriever(
    vector_store: QdrantVectorStore,
    metadata_filter: dict | None = None,
):
    top_k = int(os.getenv("RETRIEVAL_TOP_K", "5"))

    search_kwargs = {
        "k": top_k
    }

    if metadata_filter:
        conditions = [
            models.FieldCondition(
                key=f"{vector_store.metadata_payload_key}.{key}",
                match=models.MatchValue(value=value)
            )
            for key, value in metadata_filter.items()
        ]

        search_kwargs["filter"] = models.Filter(
            must=conditions
        )

    retriever = vector_store.as_retriever(
        search_kwargs=search_kwargs
    )

    return retriever
