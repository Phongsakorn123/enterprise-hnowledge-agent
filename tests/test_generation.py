from src.generation.generator import get_llm, generate_answer
from src.generation.prompt import get_rag_prompt
from langchain_core.documents import Document


def test_llm():
    llm = get_llm()

    response = llm.invoke(
        "Explain RAG in simple terms."
    )

    print("\nLLM Response:")
    print(response.content)


def test_rag_prompt():
    prompt = get_rag_prompt()

    messages = prompt.format_messages(
        context="บริษัทอนุญาตให้พนักงาน Work from Home ได้ 2 วันต่อสัปดาห์",
        question="พนักงานสามารถ Work from Home ได้กี่วัน?"
    )

    print("\nFormatted Prompt:")

    for message in messages:
        print(f"\nRole: {message.type}")
        print(f"Content:\n{message.content}")


def test_generate_answer():
    question = "พนักงานสามารถ Work from Home ได้กี่วัน?"

    documents = [
        Document(
            page_content="บริษัทอนุญาตให้พนักงาน Work from Home ได้ 2 วันต่อสัปดาห์",
            metadata={
                "source": "remote_work_policy.pdf",
                "page": 1
            }
        )
    ]

    answer = generate_answer(
        question=question,
        documents=documents
    )

    print("\nGenerated Answer:")
    print(answer)


if __name__ == "__main__":
    test_generate_answer()