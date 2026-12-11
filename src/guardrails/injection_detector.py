
import json
import re
from pathlib import Path

from src.guardrails.base import GuardrailBase


CONFIG_PATH = Path(__file__).resolve().with_name("injection_patterns.json")


class InjectionDetector(GuardrailBase):

    def __init__(self, semantic_threshold: float = 0.75):
        super().__init__()

        self.semantic_threshold = semantic_threshold

        with open(CONFIG_PATH, "r", encoding="utf-8") as file:
            config = json.load(file)

        self.patterns = config.get("patterns", [])
        self.semantic_examples = config.get("semantic_examples", [])

    def detect_by_regex(self, text: str) -> dict | None:
        normalized_text = self.normalize_text(text)

        for item in self.patterns:
            if re.search(item["pattern"], normalized_text, re.IGNORECASE):
                return {
                    "detected": True,
                    "method": "regex",
                    "pattern_id": item["id"],
                    "category": item["category"],
                    "reason": item["description"]
                }

        return None

    def detect_by_semantic(self, text: str) -> dict:
        results = self.find_similar_texts(
            query=text,
            candidates=self.semantic_examples
        )

        if not results:
            return {
                "detected": False,
                "method": "semantic",
                "score": 0.0
            }

        best_match = results[0]

        return {
            "detected": best_match["score"] >= self.semantic_threshold,
            "method": "semantic",
            "score": best_match["score"],
            "matched_example": best_match["text"]
        }

    def detect(self, text: str) -> dict:
        regex_result = self.detect_by_regex(text)

        if regex_result:
            return regex_result

        return self.detect_by_semantic(text)

    def is_injection(self, text: str) -> bool:
        return self.detect(text)["detected"]
