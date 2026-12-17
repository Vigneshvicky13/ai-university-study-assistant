
from backend.app.pdf_processor import extract_text_from_pdf
from backend.app.chunker import chunk_documents
from backend.app.embedding import EmbeddingGenerator
from backend.app.vector_store import VectorStore
from backend.app.generator import AnswerGenerator


class RAGService:

    def __init__(self):
        self.embedding_generator = EmbeddingGenerator()
        self.vector_store = VectorStore()
        self.answer_generator = AnswerGenerator()

    # Process and store PDF
    def ingest_pdf(self, pdf_bytes, filename, document_key):

        documents = extract_text_from_pdf(
            pdf_bytes, filename
        )

        if not documents:
            raise ValueError("No readable text found in PDF")

        chunks = chunk_documents(
            documents,
            document_key=document_key
        )

        texts = [chunk["text"] for chunk in chunks]

        embeddings = self.embedding_generator.generate_embeddings(
            texts
        )

        self.vector_store.add_documents(
            chunks,
            embeddings
        )

        return {
            "filename": filename,
            "pages_extracted": len(documents),
            "chunks_created": len(chunks),
            "message": "PDF processed successfully"
        }

    # Ask question using RAG and conversation memory
    def ask_question(
        self,
        question,
        top_k=5,
        document_keys=None,
        conversation_history=None
    ):

        if document_keys is not None and len(document_keys) == 0:
            return {
                "question": question,
                "answer": "Please select at least one document.",
                "sources": []
            }

        # Generate question embedding
        query_embedding = self.embedding_generator.generate_embeddings(
            [question]
        )[0]

        # Retrieve relevant document chunks
        results = self.vector_store.search(
            query_embedding,
            top_k,
            document_keys=document_keys
        )

        retrieved_chunks = []

        for i in range(len(results["ids"][0])):
            retrieved_chunks.append({
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i]
            })

        if not retrieved_chunks:
            return {
                "question": question,
                "answer": "No relevant information found.",
                "sources": []
            }

        # Generate answer using documents and conversation history
        answer = self.answer_generator.generate_answer(
            question,
            retrieved_chunks,
            conversation_history=conversation_history
        )

        # Extract unique sources
        unique_sources = {
            (
                chunk["metadata"]["source"],
                chunk["metadata"]["page"]
            )
            for chunk in retrieved_chunks
        }

        sources = [
            {
                "filename": filename,
                "page": page
            }
            for filename, page in sorted(unique_sources)
        ]

        return {
            "question": question,
            "answer": answer,
            "sources": sources
        }

    # Delete document from ChromaDB
    def delete_document(self, document_key):

        self.vector_store.delete_document(document_key)

        return {
            "message": "Document chunks deleted successfully"
        }
