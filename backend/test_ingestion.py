
from backend.app.pdf_processor import extract_text_from_pdf
from backend.app.chunker import chunk_documents
from backend.app.embedding import EmbeddingGenerator

# 1. Read PDF
PDF_PATH = "Operating_Systems.pdf"

with open(PDF_PATH, "rb") as file:
    pdf_bytes = file.read()

# 2. Extract text
documents = extract_text_from_pdf(
    pdf_bytes,
    "Operating_Systems.pdf"
)

# 3. Generate chunks
chunks = chunk_documents(
    documents,
    chunk_size=1000,
    chunk_overlap=150
)

# 4. Generate embeddings
texts = [chunk["text"] for chunk in chunks]

generator = EmbeddingGenerator()
embeddings = generator.generate_embeddings(texts)

# 5. Validate
print("Pages extracted:", len(documents))
print("Total chunks:", len(chunks))
print("Total embeddings:", len(embeddings))
print("Embedding dimensions:", embeddings.shape)

# 6. Check first chunk
print("\nFirst chunk ID:", chunks[0]["id"])
print("First chunk metadata:", chunks[0]["metadata"])
print("First chunk embedding:", embeddings[0][:10])
