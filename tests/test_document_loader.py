
from src.ingestion.document_loader import load_all_documents

documents = load_all_documents()

print(f"Total documents loaded: {len(documents)}")

for index, document in enumerate(documents, start=1):
    print(f"\nDocument {index}")
    print("Source:", document.metadata.get("source"))
    print("Type:", document.metadata.get("source_type"))
    print("Authority:", document.metadata.get("authority"))
    print("Content preview:", document.page_content[:150])
