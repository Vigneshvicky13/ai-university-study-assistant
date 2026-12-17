
from backend.app.embedding import EmbeddingGenerator
from backend.app.vector_store import VectorStore

# Initialize components
generator = EmbeddingGenerator()
vector_store = VectorStore()

# Ask a question
query = "What are the main functions of an operating system?"

# Convert question into an embedding
query_embedding = generator.generate_embeddings([query])[0]

# Retrieve top 5 relevant chunks
results = vector_store.search(
    query_embedding,
    top_k=5
)

# Display results
print("\nQuestion:", query)

for i in range(len(results["ids"][0])):
    print("\n----------------------------")
    print("Result:", i + 1)
    print("Chunk ID:", results["ids"][0][i])
    print("Metadata:", results["metadatas"][0][i])
    print("Distance:", results["distances"][0][i])
    print("Text:", results["documents"][0][i])
