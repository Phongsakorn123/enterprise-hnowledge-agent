
from src.guardrails.topic_manager import TopicManager


def test_topic_manager():

    topic_manager = TopicManager()

    print("\n=== TOPIC MANAGER TEST ===")

    # First call: Load documents
    references_1 = topic_manager.get_domain_references()

    print(f"\nFirst call: {len(references_1)} references")

    # Second call: Use cache
    references_2 = topic_manager.get_domain_references()

    print(f"Second call: {len(references_2)} references")

    # Check whether the same cached object is returned
    print(
        f"Using cache: {references_1 is references_2}"
    )

    print("\n=== SOURCES ===")

    for reference in references_1:
        print(reference["source"])


if __name__ == "__main__":
    test_topic_manager()
