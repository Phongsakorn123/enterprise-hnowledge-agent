
# from src.ingestion.document_splitter import load_and_split_documents
# from src.retrieval.vector_store import create_vector_store

# # 1. Load และ Split เอกสาร
# chunks = load_and_split_documents()

# print("Total chunks:", len(chunks))

# # 2. สร้าง Vector Store และบันทึกลง Qdrant
# vector_store = create_vector_store(chunks)

# print("Successfully stored documents in Qdrant!")

# # 3. ทดลองค้นหาข้อมูล
# results = vector_store.similarity_search_with_score(
#     "Can employees claim taxi expenses?",
#     k=3
# )

# for document, score in results:
#     print("\nScore:", score)
#     print("Source:", document.metadata.get("source"))
#     print("Content:", document.page_content[:200])


from src.ingestion.document_splitter import load_and_split_documents
from src.retrieval.vector_store import create_vector_store
from src.retrieval.retriever import get_retriever

# 1. Load และ Split เอกสาร
chunks = load_and_split_documents()

print("Total chunks:", len(chunks))

# 2. สร้าง Vector Store
vector_store = create_vector_store(chunks)

print("Vector Store created!")

# 3. สร้าง Retriever
retriever = get_retriever(vector_store)

# 4. ส่งคำถามเข้า Retriever
query = "Can employees claim taxi expenses?"

results = retriever.invoke(query)

# 5. แสดงผลลัพธ์
print("\nRetrieved Documents:", len(results))

for index, document in enumerate(results, start=1):
    print(f"\n--- Result {index} ---")
    print("Source:", document.metadata.get("source"))
    print("Content:", document.page_content[:200])
