
from backend.app.database import engine, Base
from backend.app.models import Document

try:
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

except Exception as e:
    print("Table creation failed:")
    print(e)
