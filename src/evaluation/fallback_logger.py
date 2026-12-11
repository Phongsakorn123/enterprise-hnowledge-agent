
import json
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

LOG_PATH = (
    PROJECT_ROOT
    / "storage"
    / "unanswered_questions.jsonl"
)


def log_unanswered_question(
    question: str,
    reason: str,
    sources: list[str] | None = None,
    max_score: float | None = None,
):
    """
    Append one unanswered question as a JSON record.
    """

    LOG_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    record = {
        "question": question,
        "reason": reason,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "sources": sources or [],
        "max_rerank_score": (
            float(max_score)
            if max_score is not None
            else None
        ),
    }

    with open(
        LOG_PATH,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            json.dumps(
                record,
                ensure_ascii=False
            ) + "\n"
        )
