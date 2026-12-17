
import uuid

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import joinedload
from sqlalchemy import func

from backend.app.rag_service import RAGService
from backend.app.database import SessionLocal
from backend.app.models import Document, Conversation, ChatMessage


# 1. Create FastAPI application
app = FastAPI(
    title="AI University Study Assistant",
    description="RAG-powered academic learning platform",
    version="1.0.0"
)


# 2. Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 3. Initialize RAG service
rag = RAGService()


# 4. Request models
class QuestionRequest(BaseModel):
    question: str
    top_k: int = 5
    document_ids: list[int] | None = None
    conversation_id: int | None = None


# 5. Health check
@app.get("/")
def home():
    return {
        "message": "AI University Study Assistant API is running"
    }


# 6. Create a new conversation
@app.post("/conversations")
def create_conversation():

    db = SessionLocal()

    try:
        conversation = Conversation(title="New Chat")

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        return {
            "id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at
        }

    except Exception as e:
        db.rollback()
        print("Conversation creation error:", e)

        raise HTTPException(
            status_code=500,
            detail="Failed to create conversation"
        )

    finally:
        db.close()


# 7. Get all conversations
@app.get("/conversations")
def get_conversations():

    db = SessionLocal()

    try:
        conversations = (
            db.query(Conversation)
            .order_by(Conversation.updated_at.desc())
            .all()
        )

        return [
            {
                "id": conversation.id,
                "title": conversation.title,
                "created_at": conversation.created_at,
                "updated_at": conversation.updated_at
            }
            for conversation in conversations
        ]

    except Exception as e:
        print("Conversation retrieval error:", e)

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve conversations"
        )

    finally:
        db.close()


# 8. Get messages from a conversation
@app.get("/conversations/{conversation_id}")
def get_conversation_messages(conversation_id: int):

    db = SessionLocal()

    try:
        conversation = (
            db.query(Conversation)
            .options(joinedload(Conversation.messages))
            .filter(Conversation.id == conversation_id)
            .first()
        )

        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )

        messages = sorted(
            conversation.messages,
            key=lambda message: (
                message.created_at,
                message.id
            )
        )

        return {
            "id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at,
            "messages": [
                {
                    "id": message.id,
                    "role": message.role,
                    "content": message.content,
                    "created_at": message.created_at
                }
                for message in messages
            ]
        }

    except HTTPException:
        raise

    except Exception as e:
        print("Message retrieval error:", e)

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve conversation messages"
        )

    finally:
        db.close()


# 9. Delete a conversation
@app.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: int):

    db = SessionLocal()

    try:
        conversation = (
            db.query(Conversation)
            .filter(Conversation.id == conversation_id)
            .first()
        )

        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )

        db.delete(conversation)
        db.commit()

        return {
            "message": "Conversation deleted successfully",
            "conversation_id": conversation_id
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        print("Conversation deletion error:", e)

        raise HTTPException(
            status_code=500,
            detail="Failed to delete conversation"
        )

    finally:
        db.close()


# 10. Upload PDF
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    pdf_bytes = await file.read()
    db = SessionLocal()

    document_key = str(uuid.uuid4())

    try:
        result = rag.ingest_pdf(
            pdf_bytes,
            file.filename,
            document_key
        )

        document = Document(
            filename=result["filename"],
            document_key=document_key,
            pages_extracted=result["pages_extracted"],
            chunks_created=result["chunks_created"]
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        result["document_id"] = document.id
        result["document_key"] = document_key

        return result

    except ValueError as e:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        db.rollback()
        print("Upload error:", e)

        try:
            rag.delete_document(document_key)
        except Exception as cleanup_error:
            print("ChromaDB cleanup error:", cleanup_error)

        raise HTTPException(
            status_code=500,
            detail="PDF processing or database saving failed"
        )

    finally:
        db.close()
        await file.close()


# 11. Get all uploaded documents
@app.get("/documents")
def get_documents():

    db = SessionLocal()

    try:
        documents = (
            db.query(Document)
            .order_by(Document.uploaded_at.desc())
            .all()
        )

        return [
            {
                "id": doc.id,
                "filename": doc.filename,
                "document_key": doc.document_key,
                "pages_extracted": doc.pages_extracted,
                "chunks_created": doc.chunks_created,
                "uploaded_at": doc.uploaded_at
            }
            for doc in documents
        ]

    except Exception as e:
        print("Document retrieval error:", e)

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve documents"
        )

    finally:
        db.close()


# 12. Delete document
@app.delete("/documents/{document_id}")
def delete_document(document_id: int):

    db = SessionLocal()

    try:
        document = (
            db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        if not document.document_key:
            raise HTTPException(
                status_code=409,
                detail="Document requires migration before deletion"
            )

        filename = document.filename
        document_key = document.document_key

        # Delete chunks from ChromaDB
        rag.delete_document(document_key)

        # Delete metadata from PostgreSQL
        db.delete(document)
        db.commit()

        return {
            "message": "Document deleted successfully",
            "document_id": document_id,
            "filename": filename
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        print("Document deletion error:", e)

        raise HTTPException(
            status_code=500,
            detail="Failed to delete document"
        )

    finally:
        db.close()


# 13. Ask question using RAG and conversation memory
@app.post("/ask")
def ask_question(request: QuestionRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    if not 1 <= request.top_k <= 10:
        raise HTTPException(
            status_code=400,
            detail="top_k must be between 1 and 10"
        )

    db = SessionLocal()

    try:
        # Find or create conversation
        if request.conversation_id is not None:

            conversation = (
                db.query(Conversation)
                .filter(
                    Conversation.id == request.conversation_id
                )
                .first()
            )

            if not conversation:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found"
                )

        else:
            conversation = Conversation(title="New Chat")
            db.add(conversation)
            db.flush()

        # Retrieve last 10 messages from this conversation
        previous_messages = (
            db.query(ChatMessage)
            .filter(
                ChatMessage.conversation_id == conversation.id
            )
            .order_by(
                ChatMessage.created_at.desc(),
                ChatMessage.id.desc()
            )
            .limit(10)
            .all()
        )

        # Restore chronological order
        previous_messages.reverse()

        conversation_history = [
            {
                "role": message.role,
                "content": message.content
            }
            for message in previous_messages
        ]

        # Document filtering
        document_keys = None

        if request.document_ids is not None:

            if len(request.document_ids) == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Please select at least one document"
                )

            selected_ids = set(request.document_ids)

            selected_documents = (
                db.query(Document)
                .filter(Document.id.in_(selected_ids))
                .all()
            )

            # Validate document IDs
            if len(selected_documents) != len(selected_ids):
                raise HTTPException(
                    status_code=404,
                    detail="One or more selected documents were not found"
                )

            # Check legacy documents
            if any(
                doc.document_key is None
                for doc in selected_documents
            ):
                raise HTTPException(
                    status_code=409,
                    detail="One or more selected documents require migration before filtered search"
                )

            document_keys = [
                doc.document_key
                for doc in selected_documents
            ]

        # Generate answer with conversation memory
        result = rag.ask_question(
            request.question,
            request.top_k,
            document_keys=document_keys,
            conversation_history=conversation_history
        )

        # Save user message
        user_message = ChatMessage(
            conversation_id=conversation.id,
            role="user",
            content=request.question
        )

        # Save assistant message
        assistant_message = ChatMessage(
            conversation_id=conversation.id,
            role="assistant",
            content=result["answer"]
        )

        db.add_all([
            user_message,
            assistant_message
        ])

        # Set title from first question
        if conversation.title == "New Chat":
            conversation.title = request.question[:60]

        # Update conversation timestamp
        conversation.updated_at = func.now()

        db.commit()

        result["conversation_id"] = conversation.id

        return result

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print("Question error:", e)

        raise HTTPException(
            status_code=500,
            detail="Failed to generate answer"
        )

    finally:
        db.close()
