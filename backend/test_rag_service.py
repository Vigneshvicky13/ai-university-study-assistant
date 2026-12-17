
from backend.app.rag_service import RAGService

rag = RAGService()

# Ask a question using the already stored PDF
result = rag.ask_question(
    "What are the main functions of an operating system?"
)

print("\nQuestion:", result["question"])
print("\nAnswer:", result["answer"])
print("\nSources:", result["sources"])
