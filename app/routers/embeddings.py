"""
Router for embeddings management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Document, EmbeddingMetadata
from app.schemas import EmbeddingRequest, EmbeddingResponse, GenericResponse
from app.services.documents_processor import DocumentProcessor
from app.services.embeddings_service import EmbeddingsService
from app.utils.logger import app_logger

router = APIRouter()
doc_processor = DocumentProcessor()
embeddings_service = EmbeddingsService()


@router.post("/create", response_model=EmbeddingResponse)
async def create_embeddings(
        request: EmbeddingRequest,
        db: Session = Depends(get_db)
):
    """
    Create embeddings for a document
    """
    # Check if document exists
    document = db.query(Document).filter(Document.id == request.document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    if not document.content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document has no extracted content"
        )

    try:
        # Chunk the document
        chunks = doc_processor.chunk_text(
            document.content,
            chunk_size=request.chunk_size,
            overlap=request.chunk_overlap
        )

        # Store embeddings in ChromaDB
        collection_name = embeddings_service.store_document_embeddings(
            document_id=request.document_id,
            chunks=chunks
        )

        # Store metadata in PostgreSQL
        for i, chunk in enumerate(chunks):
            embedding_meta = EmbeddingMetadata(
                document_id=request.document_id,
                collection_name=collection_name,
                chunk_index=i,
                chunk_text=chunk[:500]  # Store first 500 chars for reference
            )
            db.add(embedding_meta)

        db.commit()

        app_logger.info(f"Created embeddings for document {request.document_id}")

        return EmbeddingResponse(
            document_id=request.document_id,
            chunks_created=len(chunks),
            collection_name=collection_name
        )

    except Exception as e:
        app_logger.error(f"Error creating embeddings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating embeddings: {str(e)}"
        )


@router.post("/search")
async def search_embeddings(
        query: str,
        document_id: int,
        n_results: int = 5,
        db: Session = Depends(get_db)
):
    """
    Search for similar chunks in document embeddings
    """
    # Check if document exists and has embeddings
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    # Get collection name
    embedding_meta = db.query(EmbeddingMetadata).filter(
        EmbeddingMetadata.document_id == document_id
    ).first()

    if not embedding_meta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No embeddings found for this document"
        )

    try:
        results = embeddings_service.search_similar_chunks(
            query=query,
            collection_name=embedding_meta.collection_name,
            n_results=n_results
        )

        return {
            "query": query,
            "document_id": document_id,
            "results": results
        }

    except Exception as e:
        app_logger.error(f"Error searching embeddings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching embeddings: {str(e)}"
        )