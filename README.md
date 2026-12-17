# AI University Study Assistant 🎓

An AI-powered university study assistant that allows students to upload academic PDFs and interact with their study materials through an intelligent Retrieval-Augmented Generation (RAG) system.

Instead of manually searching through lengthy documents, students can ask questions and receive context-aware answers with relevant source references.

## ✨ Features

- **PDF Upload:** Upload and manage multiple academic PDF documents.
- **Intelligent Document Processing:** Extract text from PDFs and split it into smaller, overlapping chunks.
- **Semantic Search:** Find relevant information using vector embeddings.
- **AI-Powered Question Answering:** Ask questions and receive answers generated using Google Gemini.
- **Source References:** View the document name and page number associated with retrieved information.
- **Document Selection:** Choose specific documents as knowledge sources or search across all uploaded documents.
- **Chat History:** Create, access, and delete previous conversations.
- **Persistent Storage:** Store document metadata and conversations in PostgreSQL.
- **Vector Database:** Store and retrieve document embeddings using ChromaDB.

## 🛠️ Tech Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- ChromaDB
- PyMuPDF
- Sentence Transformers
- Google Gemini API

### Frontend
- React.js
- Vite
- Axios
- React Markdown
- remark-gfm

### AI & RAG
- Retrieval-Augmented Generation (RAG)
- `all-MiniLM-L6-v2` Sentence Transformer
- Semantic similarity search
- Gemini 2.5 Flash

## 🏗️ System Architecture

1. **Document Upload:** The user uploads a PDF through the React frontend.
2. **Text Extraction:** PyMuPDF extracts text page by page.
3. **Text Chunking:** Extracted content is divided into chunks of 1,000 characters with 150 characters of overlap.
4. **Embedding Generation:** Sentence Transformers converts chunks into 384-dimensional vector embeddings.
5. **Vector Storage:** ChromaDB stores embeddings along with document metadata.
6. **Question Processing:** The user's question is converted into an embedding.
7. **Semantic Retrieval:** ChromaDB retrieves the most relevant document chunks.
8. **Answer Generation:** Retrieved context is passed to Gemini 2.5 Flash to generate a grounded response.
9. **Source Attribution:** Relevant document names and page numbers are returned alongside the answer.

## 📂 Project Structure

```text
ai-university-study-assistant/
│
├── backend/
│   ├── app/
│   │   ├── services/
│   │   ├── __init__.py
│   │   ├── chunker.py
│   │   ├── database.py
│   │   ├── embedding.py
│   │   ├── generator.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── pdf_processor.py
│   │   ├── rag_service.py
│   │   └── vector_store.py
│   │
│   └── create_tables.py
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── assets/
│       ├── App.css
│       ├── App.jsx
│       ├── api.js
│       ├── index.css
│       └── main.jsx
│
├── requirements.txt
├── .git
