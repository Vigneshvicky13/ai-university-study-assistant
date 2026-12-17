
from backend.app.pdf_processor import extract_text_from_pdf
from backend.app.chunker import chunk_documents

PDF_PATH = "Operating_Systems.pdf"

with open(PDF_PATH, "rb") as file:
    pdf_bytes = file.read()

documents = extract_text_from_pdf(
    pdf_bytes,
    "Operating_Systems.pdf"
)

chunks = chunk_documents(
    documents,
    chunk_size=1000,
    chunk_overlap=150
)

print("Total pages:", len(documents))
print("Total chunks:", len(chunks))

for chunk in chunks[:5]:
    print("\n------------------------")
    print("ID:", chunk["id"])
    print("Metadata:", chunk["metadata"])
    print("Text:", chunk["text"][:300])
    print("Character count:", len(chunk["text"]))
