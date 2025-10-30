"""
Router for chat and workflow execution endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import time

from app.database import get_db
from app.models import Workflow, ChatMessage, EmbeddingMetadata
from app.schemas import ChatQueryRequest, ChatMessageResponse, ChatHistoryResponse
from app.services.llm_service import LLMService
from app.services.embeddings_service import EmbeddingsService
from app.utils.logger import app_logger

router = APIRouter()
llm_service = LLMService()
embeddings_service = EmbeddingsService()


@router.post("/query", response_model=ChatMessageResponse)
async def process_query(
        request: ChatQueryRequest,
        db: Session = Depends(get_db)
):
    """
    Process a chat query through the workflow
    """
    start_time = time.time()

    # Get workflow
    workflow = db.query(Workflow).filter(Workflow.id == request.workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )

    try:
        # Parse workflow definition
        workflow_def = workflow.definition_json
        nodes = workflow_def.get("nodes", [])
        edges = workflow_def.get("edges", [])

        # Extract component configurations
        kb_component = None
        llm_component = None

        for node in nodes:
            node_type = node.get("type")
            if node_type == "knowledgeBase":
                kb_component = node.get("data", {})
            elif node_type == "llmEngine":
                llm_component = node.get("data", {})

        # Step 1: Get context from KnowledgeBase (if configured)
        context = None
        if kb_component and kb_component.get("documentId"):
            document_id = kb_component.get("documentId")

            # Check if embeddings exist
            embedding_meta = db.query(EmbeddingMetadata).filter(
                EmbeddingMetadata.document_id == document_id
            ).first()

            if embedding_meta:
                # Search for relevant chunks
                search_results = embeddings_service.search_similar_chunks(
                    query=request.query,
                    collection_name=embedding_meta.collection_name,
                    n_results=3
                )

                # Combine top results as context
                context = "\n\n".join([r['document'] for r in search_results])
                app_logger.info(f"Retrieved context from document {document_id}")

        # Step 2: Generate response with LLM
        llm_model = llm_component.get("model", "gemini-2.5-flash") if llm_component else "gemini-2.5-flash"
        custom_prompt = llm_component.get("systemPrompt") if llm_component else None

        llm_response = llm_service.generate_response(
            query=request.query,
            context=context,
            custom_prompt=custom_prompt,
            model=llm_model
        )

        # Calculate response time
        response_time = int((time.time() - start_time) * 1000)

        # Save chat message
        chat_message = ChatMessage(
            workflow_id=request.workflow_id,
            query=request.query,
            response=llm_response["response"],
            context_used=context[:1000] if context else None,  # Store first 1000 chars
            llm_model=llm_response["model"],
            response_time=response_time
        )

        db.add(chat_message)
        db.commit()
        db.refresh(chat_message)

        app_logger.info(f"Query processed in {response_time}ms")

        return chat_message

    except Exception as e:
        app_logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}"
        )


@router.get("/history/{workflow_id}", response_model=ChatHistoryResponse)
async def get_chat_history(
        workflow_id: int,
        skip: int = 0,
        limit: int = 50,
        db: Session = Depends(get_db)
):
    """
    Get chat history for a workflow
    """
    # Check if workflow exists
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )

    # Get messages
    messages = db.query(ChatMessage).filter(
        ChatMessage.workflow_id == workflow_id
    ).order_by(ChatMessage.timestamp.desc()).offset(skip).limit(limit).all()

    total = db.query(ChatMessage).filter(
        ChatMessage.workflow_id == workflow_id
    ).count()

    return ChatHistoryResponse(
        messages=messages,
        total=total
    )


@router.delete("/history/{workflow_id}")
async def clear_chat_history(
        workflow_id: int,
        db: Session = Depends(get_db)
):
    """
    Clear chat history for a workflow
    """
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )

    deleted_count = db.query(ChatMessage).filter(
        ChatMessage.workflow_id == workflow_id
    ).delete()

    db.commit()

    app_logger.info(f"Deleted {deleted_count} messages for workflow {workflow_id}")

    return {
        "success": True,
        "message": f"Deleted {deleted_count} messages"
    }