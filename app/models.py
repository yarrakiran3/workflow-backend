"""
SQLAlchemy ORM Models for database tables
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Document(Base):
    """
    Model for storing document information
    """
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    content = Column(Text, nullable=True)  # Extracted text content
    file_path = Column(String(512), nullable=False)  # Path to stored file
    file_size = Column(Integer)  # File size in bytes
    mime_type = Column(String(100))
    upload_date = Column(DateTime, default=datetime.utcnow)

    # Metadata
    page_count = Column(Integer, nullable=True)
    processing_status = Column(String(50), default="pending")  # pending, processing, completed, failed
    error_message = Column(Text, nullable=True)

    def __repr__(self):
        return f"<Document(id={self.id}, filename='{self.filename}')>"


class Workflow(Base):
    """
    Model for storing workflow definitions
    """
    __tablename__ = "workflows"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    # Store workflow as JSON (nodes, edges, configurations)
    definition_json = Column(JSON, nullable=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Status
    is_active = Column(String(20), default="active")  # active, inactive, draft

    # Relationships
    chat_messages = relationship("ChatMessage", back_populates="workflow", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Workflow(id={self.id}, name='{self.name}')>"


class ChatMessage(Base):
    """
    Model for storing chat messages and responses
    """
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)

    # Message content
    query = Column(Text, nullable=False)
    response = Column(Text, nullable=False)

    # Context and metadata
    context_used = Column(Text, nullable=True)  # Context from KnowledgeBase
    llm_model = Column(String(100), nullable=True)  # Which LLM was used

    # Timestamps
    timestamp = Column(DateTime, default=datetime.utcnow)
    response_time = Column(Integer, nullable=True)  # Response time in milliseconds

    # Relationships
    workflow = relationship("Workflow", back_populates="chat_messages")

    def __repr__(self):
        return f"<ChatMessage(id={self.id}, workflow_id={self.workflow_id})>"


class EmbeddingMetadata(Base):
    """
    Model for storing embedding metadata
    (The actual embeddings are stored in ChromaDB)
    """
    __tablename__ = "embedding_metadata"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)

    # ChromaDB collection information
    collection_name = Column(String(255), nullable=False)
    chunk_index = Column(Integer, nullable=False)  # Which chunk of the document
    chunk_text = Column(Text, nullable=True)  # The actual text chunk

    # Embedding info
    embedding_model = Column(String(100), default="text-embedding-ada-002")
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<EmbeddingMetadata(id={self.id}, document_id={self.document_id})>"