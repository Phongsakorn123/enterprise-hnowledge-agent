from src.retrieval.embeddings import get_embeddings

embeddings = get_embeddings()

text = "Employees can claim taxi expenses for business trips."

vector = embeddings.embed_query(text)

print("Vector dimension:", len(vector))
print("Vector preview:", vector[:10])