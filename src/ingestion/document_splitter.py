from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from src.ingestion.document_loader import load_all_documents


def split_documents(
    documents: list[Document],
) -> list[Document]:

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)

    return chunks


def load_and_split_documents() -> list[Document]:
    documents = load_all_documents()
    chunks = split_documents(documents)

    return chunks