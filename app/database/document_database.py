import os
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Documents(Base):
    __tablename__ = "Documents"
    id = Column(Integer, primary_key=True)
    title = Column(String(length=128), nullable=False)
    content = Column(String(length=4096), nullable=False)
    summary = Column(String(length=512), nullable=True)
    date = Column(DateTime, default=datetime.now)

# Create a SQLite database engine (file named 'documents.db')
engine = create_engine(os.getenv("DATBASE_URL", "sqlite:///documents.db"))

# Create tables in the database (if they don’t exist)
Base.metadata.create_all(engine)

# Make connection to database through session
Session = sessionmaker(bind=engine)

# Connect database in 'POST/documents'
def get_db():
    db = Session()
    try:
        yield db
    finally:
        db.close()
