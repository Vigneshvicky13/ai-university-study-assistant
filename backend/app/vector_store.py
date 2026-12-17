
import chromadb


class VectorStore:

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path="./chroma_db"
        )

        self.collection = self.client.get_or_create_collection(
            name="university_documents",
            metadata={"hnsw:space": "cosine"}
        )

    # Add document chunks and embeddings
    def add_documents(self, chunks, embeddings):

        self.collection.upsert(
            ids=[chunk["id"] for chunk in chunks],
            documents=[chunk["text"] for chunk in chunks],
            embeddings=embeddings.tolist(),
            metadatas=[
                chunk["metadata"] for chunk in chunks
            ]
        )

    # Search relevant chunks
    def search(self, query_embedding, top_k=5, document_keys=None):

        query_filter = None

        if document_keys:
            query_filter = {
                "document_key": {
                "$in": document_keys
                }
            }

        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k,
            where=query_filter
        )

        return results

    # Count stored chunks
    def count(self):
        return self.collection.count()

    # Delete chunks using unique document identifier
    def delete_document(self, document_key):

        self.collection.delete(
            where={"document_key": document_key}
        )
