
import numpy as np

from src.retrieval.embeddings import get_embeddings


class GuardrailBase:

    def __init__(self):
        self.embeddings = get_embeddings()

    def normalize_text(self, text: str) -> str:
        return " ".join(text.lower().strip().split())

    def get_embedding(self, text: str) -> list[float]:
        normalized_text = self.normalize_text(text)

        return self.embeddings.embed_query(normalized_text)

    def calculate_similarity(
        self,
        vector_a: list[float],
        vector_b: list[float]
    ) -> float:

        similarity = np.dot(vector_a, vector_b) / (
            np.linalg.norm(vector_a) * np.linalg.norm(vector_b)
        )

        return float(similarity)

    def find_similar_texts(
        self,
        query: str,
        candidates: list[str]
    ) -> list[dict]:

        query_vector = self.get_embedding(query)

        results = []

        for candidate in candidates:
            candidate_vector = self.get_embedding(candidate)

            score = self.calculate_similarity(
                query_vector,
                candidate_vector
            )

            results.append({
                "text": candidate,
                "score": score
            })

        return sorted(
            results,
            key=lambda item: item["score"],
            reverse=True
        )
