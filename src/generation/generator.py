import os

from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_core.documents import Document

from src.generation.prompt import get_rag_prompt

load_dotenv()


def get_llm() -> ChatOllama:

    model_name = os.getenv(
        "LLM_MODEL",
        "qwen2.5:3b"
    )

    return ChatOllama(
        model=model_name,
        temperature=0
    )


def sort_documents(
    documents: list[Document]
) -> list[Document]:

    return sorted(
        documents,
        key=lambda doc: (
            doc.metadata.get("authority") != "official",
            -float(doc.metadata.get("rerank_score", 0))
        )
    )


def format_context(
    documents: list[Document]
) -> str:

    authority_instruction = """
Official documents are the primary authority
for company policies.

Unofficial documents may provide supporting
information or additional explanations.

If unofficial information contradicts official
information, follow the official information.

Unofficial information must not be presented
as confirmed official company policy.
"""

    context_parts = [authority_instruction]

    for document in documents:

        source = document.metadata.get(
            "source", "Unknown"
        )

        source_type = document.metadata.get(
            "source_type", "unknown"
        )

        authority = document.metadata.get(
            "authority", "unknown"
        )

        context_parts.append(f"""
[DOCUMENT]

Source: {source}
Source Type: {source_type}
Authority: {authority}

Content:
{document.page_content}

[/DOCUMENT]
""")

    return "\n\n".join(context_parts)


def generate_answer(
    question: str,
    documents: list[Document]
) -> str:

    if not documents:
        return "ไม่พบข้อมูลที่เพียงพอสำหรับตอบคำถามนี้"

    llm = get_llm()

    selected_documents = sort_documents(documents)

    context = format_context(selected_documents)

    prompt = get_rag_prompt()

    chain = prompt | llm

    response = chain.invoke({
        "context": context,
        "question": question
    })

    answer = response.content

    sources = []

    for document in selected_documents:

        source = document.metadata.get(
            "source", "Unknown"
        )

        authority = document.metadata.get(
            "authority", "unknown"
        )

        page = document.metadata.get("page")

        if page is not None:
            source_label = f"{source} (Page {int(page) + 1})"
        else:
            source_label = source

        if authority != "official":
            source_label += f" [{authority.capitalize()}]"

        if source_label not in sources:
            sources.append(source_label)

    if sources:

        answer += "\n\n### Sources\n"

        for source in sources:
            answer += f"- {source}\n"

    return answer