
from backend.app.pdf_processor import extract_text_from_pdf
from backend.app.chunker import chunk_documents
from backend.app.embedding import EmbeddingGenerator
from backend.app.vector_store import VectorStore

# Read PDF
with open("Operating_Systems.pdf", "rb") as file:
    pdf_bytes = file.read()

# Extract and chunk
documents = extract_text_from_pdf(
    pdf_bytes,
    "Operating_Systems.pdf"
)

chunks = chunk_documents(documents)

# Generate embeddings
generator = EmbeddingGenerator()
texts = [chunk["text"] for chunk in chunks]
embeddings = generator.generate_embeddings(texts)

# Store in ChromaDB
vector_store = VectorStore()
vector_store.add_documents(chunks, embeddings)

print("Stored chunks:", vector_store.count())
