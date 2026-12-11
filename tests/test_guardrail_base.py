
from src.guardrails.base import GuardrailBase


def test_guardrail_base():
    guardrail = GuardrailBase()

    results = guardrail.find_similar_texts(
        query="บริษัทคืนเงินค่าเดินทางอย่างไร",
        candidates=[
            "How to claim travel expenses",
            "Employee leave policy",
            "Remote work policy",
            "How to request reimbursement for business trips"
        ]
    )

    print("\n=== SEMANTIC SIMILARITY TEST ===")

    for result in results:
        print(f"Score: {result['score']:.4f}")
        print(f"Text: {result['text']}")
        print("-" * 40)


if __name__ == "__main__":
    test_guardrail_base()
