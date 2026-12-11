import os

from dotenv import load_dotenv
from sentence_transformers import CrossEncoder
from langchain_core.documents import Document

load_dotenv()


class DocumentReranker:

    def __init__(
        self,
        model_name: str = "BAAI/bge-reranker-v2-m3"
    ):
        self.model = CrossEncoder(model_name)

        self.official_threshold = float(
            os.getenv(
                "RERANK_OFFICIAL_THRESHOLD",
                "0.0005"
            )
        )

        self.unofficial_threshold = float(
            os.getenv(
                "RERANK_UNOFFICIAL_THRESHOLD",
                "0.01"
            )
        )

    def get_threshold(
        self,
        document: Document
    ) -> float:

        authority = document.metadata.get(
            "authority", "unknown"
        )

        if authority == "official":
            return self.official_threshold

        return self.unofficial_threshold

    def rerank(
        self,
        question: str,
        documents: list[Document],
        top_k: int = 3
    ) -> list[Document]:

        if not documents:
            return []

        pairs = [
            (question, document.page_content)
            for document in documents
        ]

        scores = self.model.predict(pairs)

        filtered_documents = []

        for document, score in zip(documents, scores):

            score = float(score)

            threshold = self.get_threshold(document)

            document.metadata["rerank_score"] = score

            document.metadata["rerank_threshold"] = threshold

            if score >= threshold:
                filtered_documents.append(
                    (document, score)
                )

        ranked_documents = sorted(
            filtered_documents,
            key=lambda item: item[1],
            reverse=True
        )

        selected_documents = ranked_documents[:top_k]

        selected_documents.sort(
            key=lambda item: (
                item[0].metadata.get("authority")
                != "official"
            )
        )

        return [
            document
            for document, score in selected_documents
        ]