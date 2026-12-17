
from backend.app.database import engine, Base
from backend.app.models import Document, Conversation, ChatMessage

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")
