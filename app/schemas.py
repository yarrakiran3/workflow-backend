"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# Document Schemas
class DocumentBase(BaseModel):
    filename: str


class DocumentCreate(DocumentBase):
    pass


class DocumentResponse(DocumentBase):
    id: int
    original_filename: str
    file_size: Optional[int]
    upload_date: datetime
    processing_status: str
    page_count: Optional[int]

    class Config:
        from_attributes = True


# Workflow Schemas
class WorkflowBase(BaseModel):
    name: str
    description: Optional[str] = None


class WorkflowCreate(WorkflowBase):
    definition_json: Dict[str, Any]


class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    definition_json: Optional[Dict[str, Any]] = None
    is_active: Optional[str] = None


class WorkflowResponse(WorkflowBase):
    id: int
    definition_json: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    is_active: str

    class Config:
        from_attributes = True


# Chat Schemas
class ChatQueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=5000)
    workflow_id: int


class ChatMessageResponse(BaseModel):
    id: int
    workflow_id: int
    query: str
    response: str
    timestamp: datetime
    response_time: Optional[int]
    llm_model: Optional[str]

    class Config:
        from_attributes = True


class ChatHistoryResponse(BaseModel):
    messages: List[ChatMessageResponse]
    total: int


# Embedding Schemas
class EmbeddingRequest(BaseModel):
    document_id: int
    chunk_size: int = 1000
    chunk_overlap: int = 200


class EmbeddingResponse(BaseModel):
    document_id: int
    chunks_created: int
    collection_name: str


# Generic Response
class GenericResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None


# Error Response
class ErrorResponse(BaseModel):
    detail: str
    status_code: int