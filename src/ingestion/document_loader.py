
import json
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PDF_DIR = PROJECT_ROOT / "data" / "documents"
CHAT_DIR = PROJECT_ROOT / "data" / "chat_samples"


def load_pdf_documents() -> list[Document]:
    documents = []

    for pdf_path in PDF_DIR.glob("*.pdf"):
        loader = PyPDFLoader(str(pdf_path))
        pages = loader.load()

        for page in pages:
            page.metadata.update({
                "source": pdf_path.name,
                "source_type": "policy",
                "authority": "official"
            })

        documents.extend(pages)

    return documents


def load_chat_documents() -> list[Document]:
    documents = []

    for json_path in CHAT_DIR.glob("*.json"):
        with open(json_path, "r", encoding="utf-8") as file:
            conversation = json.load(file)

        messages = conversation.get("messages", [])

        chat_text = "\n".join(
            f"{message['role']}: {message['text']}"
            for message in messages
        )

        document = Document(
            page_content=chat_text,
            metadata={
                "source": json_path.name,
                "source_type": "chat",
                "authority": "unofficial",
                "conversation_id": conversation.get("conversation_id"),
                "category": conversation.get("category")
            }
        )

        documents.append(document)

    return documents


def load_all_documents() -> list[Document]:
    return load_pdf_documents() + load_chat_documents()
