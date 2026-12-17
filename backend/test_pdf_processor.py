from backend.app.pdf_processor import extract_text_from_pdf

# Change this to your actual PDF location
PDF_PATH = r"Operating_Systems.pdf"

# Read PDF as bytes
with open(PDF_PATH, "rb") as file:
    pdf_bytes = file.read()

# Extract document content
documents = extract_text_from_pdf(
    pdf_bytes,
    "Operating_Systems.pdf"
)

# Display results
print("Total pages extracted:", len(documents))

for document in documents[:3]:
    print("\n----------------------------")
    print("Metadata:", document["metadata"])
    print("Extracted text:")
    print(document["text"][:500])
