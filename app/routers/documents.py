"""
Router for document management endpoints
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import os
import shutil
from pathlib import Path

from app.database import get_db
from app.models import Document
from app.schemas import DocumentResponse, GenericResponse
from app.services.documents_processor import DocumentProcessor
from app.config import settings
from app.utils.logger import app_logger

router = APIRouter()
doc_processor = DocumentProcessor()


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
        file: UploadFile = File(...),
        db: Session = Depends(get_db)
):
    """
    Upload and process a document (PDF)
    """
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported"
        )

    # Check file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning

    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE} bytes"
        )

    try:
        # Generate unique filename
        timestamp = int(time.time() * 1000)
        safe_filename = f"{timestamp}_{file.filename}"
        file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)

        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        app_logger.info(f"File saved to {file_path}")

        # Validate PDF
        if not doc_processor.validate_pdf(file_path):
            os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid PDF file"
            )

        # Extract text
        try:
            text_content, page_count = doc_processor.extract_text_from_pdf(file_path)
            processing_status = "completed"
            error_message = None
        except Exception as e:
            text_content = None
            page_count = None
            processing_status = "failed"
            error_message = str(e)
            app_logger.error(f"Error processing document: {str(e)}")

        # Create database record
        document = Document(
            filename=safe_filename,
            original_filename=file.filename,
            content=text_content,
            file_path=file_path,
            file_size=file_size,
            mime_type="application/pdf",
            page_count=page_count,
            processing_status=processing_status,
            error_message=error_message
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        app_logger.info(f"Document created with ID: {document.id}")
        return document

    except HTTPException:
        raise
    except Exception as e:
        app_logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading document: {str(e)}"
        )


@router.get("/", response_model=List[DocumentResponse])
async def list_documents(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    """
    List all documents
    """
    documents = db.query(Document).offset(skip).limit(limit).all()
    return documents


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
        document_id: int,
        db: Session = Depends(get_db)
):
    """
    Get document by ID
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    return document


@router.delete("/{document_id}", response_model=GenericResponse)
async def delete_document(
        document_id: int,
        db: Session = Depends(get_db)
):
    """
    Delete document
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    # Delete file from disk
    try:
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
    except Exception as e:
        app_logger.warning(f"Could not delete file: {str(e)}")

    # Delete from database
    db.delete(document)
    db.commit()

    app_logger.info(f"Document {document_id} deleted")
    return GenericResponse(
        success=True,
        message="Document deleted successfully"
    )


import time  # Add this import at the top