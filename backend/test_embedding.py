
from backend.app.embedding import EmbeddingGenerator

texts = [
    "An operating system manages computer resources.",
    "The OS controls hardware and software.",
    "Civil engineering involves designing structures."
]

generator = EmbeddingGenerator()

embeddings = generator.generate_embeddings(texts)

print("Number of sentences:", len(texts))
print("Embedding shape:", embeddings.shape)
print("First embedding:", embeddings[0][:10])
