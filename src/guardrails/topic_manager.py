
from langchain_core.documents import Document

from src.ingestion.document_loader import load_all_documents


class TopicManager:

    def __init__(self):
        self._references = None

    def get_domain_references(self) -> list[dict]:

        # Return cached data if already loaded
        if self._references is not None:
            return self._references

        # Load documents only once
        documents = load_all_documents()

        self._references = [
            {
                "source": document.metadata.get("source", "unknown"),
                "content": document.page_content
            }
            for document in documents
        ]

        return self._references
