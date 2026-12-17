
import uuid


def chunk_documents(
    documents: list,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
    document_key: str = None
) -> list:

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    # Generate a unique identifier if one wasn't supplied
    if document_key is None:
        document_key = str(uuid.uuid4())

    all_chunks = []

    for document in documents:
        text = document["text"]
        metadata = document["metadata"]

        start = 0
        chunk_index = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end].strip()

            if chunk_text:
                all_chunks.append({
                    "id": (
                        f"{document_key}_"
                        f"p{metadata['page']}_c{chunk_index}"
                    ),
                    "text": chunk_text,
                    "metadata": {
                        **metadata,
                        "document_key": document_key,
                        "chunk_index": chunk_index,
                        "start_char": start,
                        "end_char": end
                    }
                })

                chunk_index += 1

            if end == len(text):
                break

            start = end - chunk_overlap

    return all_chunks
