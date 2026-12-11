
from src.ingestion.document_splitter import load_and_split_documents
from src.retrieval.vector_store import (
    create_vector_store,
    delete_vector_store,
    get_vector_store,
)

def create():
    chunks = load_and_split_documents()

    print(f"Total chunks: {len(chunks)}")

    create_vector_store(chunks)

    print("Vector Store created successfully!")


def delete():
    confirm = input(
        "Are you sure you want to delete the entire Vector Store? (y/n): "
    )

    if confirm.lower() == "y":
        delete_vector_store()
    else:
        print("Deletion cancelled.")

def view_all_chunks():
    try:
        vector_store = get_vector_store()

        offset = None
        chunk_number = 0

        print("\n=== All Stored Chunks ===\n")

        while True:
            points, next_offset = vector_store.client.scroll(
                collection_name=vector_store.collection_name,
                limit=100,
                offset=offset,
                with_payload=True,
                with_vectors=False,
            )

            if not points:
                break

            for point in points:
                chunk_number += 1

                print(f"\n========== Chunk {chunk_number} ==========")
                print(f"ID: {point.id}")
                print(f"Payload: {point.payload}")

            if next_offset is None:
                break

            offset = next_offset

        print(f"\nTotal Chunks: {chunk_number}")

    except Exception as e:
        print(f"Error: {e}")
        
if __name__ == "__main__":
    print("\n=== Vector Store Management ===")
    print("1. Create Vector Store")
    print("2. Delete Vector Store")
    print("3. View All Chunks")

    choice = input("Select an option (1/2/3): ")

    if choice == "1":
        create()
    elif choice == "2":
        delete()
    elif choice == "3":
        view_all_chunks()
    else:
        print("Invalid option.")
