"""
Router for workflow management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Workflow
from app.schemas import (
    WorkflowCreate,
    WorkflowUpdate,
    WorkflowResponse,
    GenericResponse
)
from app.utils.logger import app_logger

router = APIRouter()


@router.post("/", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
async def create_workflow(
        workflow: WorkflowCreate,
        db: Session = Depends(get_db)
):
    """
    Create a new workflow
    """
    try:
        db_workflow = Workflow(
            name=workflow.name,
            description=workflow.description,
            definition_json=workflow.definition_json
        )

        db.add(db_workflow)
        db.commit()
        db.refresh(db_workflow)

        app_logger.info(f"Workflow created with ID: {db_workflow.id}")
        return db_workflow

    except Exception as e:
        app_logger.error(f"Error creating workflow: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating workflow: {str(e)}"
        )


@router.get("/", response_model=List[WorkflowResponse])
async def list_workflows(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    """
    List all workflows
    """
    workflows = db.query(Workflow).offset(skip).limit(limit).all()
    return workflows


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
        workflow_id: int,
        db: Session = Depends(get_db)
):
    """
    Get workflow by ID
    """
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    return workflow


@router.put("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
        workflow_id: int,
        workflow_update: WorkflowUpdate,
        db: Session = Depends(get_db)
):
    """
    Update workflow
    """
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )

    # Update fields if provided
    update_data = workflow_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(workflow, field, value)

    db.commit()
    db.refresh(workflow)

    app_logger.info(f"Workflow {workflow_id} updated")
    return workflow


@router.delete("/{workflow_id}", response_model=GenericResponse)
async def delete_workflow(
        workflow_id: int,
        db: Session = Depends(get_db)
):
    """
    Delete workflow
    """
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )

    db.delete(workflow)
    db.commit()

    app_logger.info(f"Workflow {workflow_id} deleted")
    return GenericResponse(
        success=True,
        message="Workflow deleted successfully"
    )