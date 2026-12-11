
from src.ingestion.document_splitter import load_and_split_documents

chunks = load_and_split_documents()

print(f"Total chunks: {len(chunks)}")

for index, chunk in enumerate(chunks[:5], start=1):
    print(f"\nChunk {index}")
    print("Source:", chunk.metadata.get("source"))
    print("Content:", chunk.page_content[:200])
