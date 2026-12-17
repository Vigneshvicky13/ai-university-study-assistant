
from backend.app.embedding import EmbeddingGenerator
from backend.app.vector_store import VectorStore
from backend.app.generator import AnswerGenerator

question = "What are the main functions of an operating system?"

# Retrieve relevant chunks
embedding_generator = EmbeddingGenerator()
vector_store = VectorStore()

query_embedding = embedding_generator.generate_embeddings(
    [question]
)[0]

results = vector_store.search(query_embedding, top_k=5)

retrieved_chunks = []

for i in range(len(results["ids"][0])):
    retrieved_chunks.append({
        "text": results["documents"][0][i],
        "metadata": results["metadatas"][0][i]
    })

# Generate answer
answer_generator = AnswerGenerator()

answer = answer_generator.generate_answer(
    question,
    retrieved_chunks
)

print("\nQuestion:", question)
print("\nGenerated Answer:\n")
print(answer)
