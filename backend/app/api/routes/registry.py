"""
Application registry API routes.

Endpoints for registering and managing external applications.
"""

from typing import List
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.db.repository import RegisteredAppRepository
from app.schemas import (
    AppRegistrationRequest,
    AppRegistrationResponse,
    ErrorResponse,
)
from app.models.statistics import RegisteredApp
from app.utils.logger import setup_logger

logger = setup_logger(__name__)
router = APIRouter()


@router.post(
    "/register",
    response_model=AppRegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        409: {"model": ErrorResponse, "description": "Application already registered"},
    },
)
async def register_application(
    request: AppRegistrationRequest,
    db: Session = Depends(get_db),
) -> AppRegistrationResponse:
    """
    Register a new external application.
    
    Allows external applications to register themselves for statistics collection.
    
    Args:
        request: Application registration details
        db: Database session
        
    Returns:
        Registration confirmation
        
    Raises:
        HTTPException: If application is already registered
    """
    # Check if app already exists
    existing_app = RegisteredAppRepository.get_app_by_name(db, request.app_name)
    if existing_app:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Application '{request.app_name}' is already registered",
        )
    
    app = RegisteredApp(
        app_name=request.app_name,
        app_url=request.app_url,
        statistics_endpoint=request.statistics_endpoint,
        description=request.description,
        collection_interval_minutes=request.collection_interval_minutes,
    )
    
    RegisteredAppRepository.create_app(db, app)
    
    logger.info(f"Registered application: {request.app_name}")
    
    return AppRegistrationResponse(
        success=True,
        message=f"Application '{request.app_name}' registered successfully",
        app_name=request.app_name,
    )


@router.get(
    "/",
    response_model=List[RegisteredApp],
)
async def list_applications(
    active_only: bool = False,
    db: Session = Depends(get_db),
) -> List[RegisteredApp]:
    """
    List all registered applications.
    
    Args:
        active_only: Return only active applications
        db: Database session
    
    Returns:
        List of registered applications
    """
    db_apps = RegisteredAppRepository.get_all_apps(db, active_only=active_only)
    
    # Convert to pydantic models
    return [
        RegisteredApp(
            app_name=app.app_name,
            app_url=app.app_url,
            statistics_endpoint=app.statistics_endpoint,
            description=app.description,
            registered_at=app.registered_at,
            last_collected=app.last_collected,
            is_active=app.is_active,
            collection_interval_minutes=app.collection_interval_minutes,
        )
        for app in db_apps
    ]


@router.get(
    "/{app_name}",
    response_model=RegisteredApp,
    responses={
        404: {"model": ErrorResponse, "description": "Application not found"},
    },
)
async def get_application(
    app_name: str,
    db: Session = Depends(get_db),
) -> RegisteredApp:
    """
    Get details of a specific registered application.
    
    Args:
        app_name: Name of the application
        db: Database session
        
    Returns:
        Application details
        
    Raises:
        HTTPException: If application is not found
    """
    db_app = RegisteredAppRepository.get_app_by_name(db, app_name)
    if not db_app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_name}' not found",
        )
    
    return RegisteredApp(
        app_name=db_app.app_name,
        app_url=db_app.app_url,
        statistics_endpoint=db_app.statistics_endpoint,
        description=db_app.description,
        registered_at=db_app.registered_at,
        last_collected=db_app.last_collected,
        is_active=db_app.is_active,
        collection_interval_minutes=db_app.collection_interval_minutes,
    )


@router.delete(
    "/{app_name}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse, "description": "Application not found"},
    },
)
async def unregister_application(
    app_name: str,
    db: Session = Depends(get_db),
) -> None:
    """
    Unregister an application.
    
    Args:
        app_name: Name of the application to unregister
        db: Database session
        
    Raises:
        HTTPException: If application is not found
    """
    deleted = RegisteredAppRepository.delete_app(db, app_name)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_name}' not found",
        )
    
    logger.info(f"Unregistered application: {app_name}")


@router.patch(
    "/{app_name}/toggle",
    response_model=RegisteredApp,
    responses={
        404: {"model": ErrorResponse, "description": "Application not found"},
    },
)
async def toggle_application_status(
    app_name: str,
    db: Session = Depends(get_db),
) -> RegisteredApp:
    """
    Toggle application active status.
    
    Args:
        app_name: Name of the application
        db: Database session
        
    Returns:
        Updated application details
        
    Raises:
        HTTPException: If application is not found
    """
    db_app = RegisteredAppRepository.toggle_app_status(db, app_name)
    if not db_app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_name}' not found",
        )
    
    status_text = "activated" if db_app.is_active else "deactivated"
    logger.info(f"Application '{app_name}' {status_text}")
    
    return RegisteredApp(
        app_name=db_app.app_name,
        app_url=db_app.app_url,
        statistics_endpoint=db_app.statistics_endpoint,
        description=db_app.description,
        registered_at=db_app.registered_at,
        last_collected=db_app.last_collected,
        is_active=db_app.is_active,
        collection_interval_minutes=db_app.collection_interval_minutes,
    )
