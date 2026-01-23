"""
Application registry API routes.

Endpoints for registering and managing external applications.
"""

from typing import List

from fastapi import APIRouter, HTTPException, status

from app.schemas import (
    AppRegistrationRequest,
    AppRegistrationResponse,
    ErrorResponse,
)
from app.models.statistics import RegisteredApp
from app.utils.logger import setup_logger

logger = setup_logger(__name__)
router = APIRouter()

# In-memory storage (in production, use a database)
registered_apps: dict[str, RegisteredApp] = {}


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
) -> AppRegistrationResponse:
    """
    Register a new external application.
    
    Allows external applications to register themselves for statistics collection.
    
    Args:
        request: Application registration details
        
    Returns:
        Registration confirmation
        
    Raises:
        HTTPException: If application is already registered
    """
    if request.app_name in registered_apps:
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
    
    registered_apps[request.app_name] = app
    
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
async def list_applications() -> List[RegisteredApp]:
    """
    List all registered applications.
    
    Returns:
        List of registered applications
    """
    return list(registered_apps.values())


@router.get(
    "/{app_name}",
    response_model=RegisteredApp,
    responses={
        404: {"model": ErrorResponse, "description": "Application not found"},
    },
)
async def get_application(app_name: str) -> RegisteredApp:
    """
    Get details of a specific registered application.
    
    Args:
        app_name: Name of the application
        
    Returns:
        Application details
        
    Raises:
        HTTPException: If application is not found
    """
    if app_name not in registered_apps:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_name}' not found",
        )
    
    return registered_apps[app_name]


@router.delete(
    "/{app_name}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse, "description": "Application not found"},
    },
)
async def unregister_application(app_name: str) -> None:
    """
    Unregister an application.
    
    Args:
        app_name: Name of the application to unregister
        
    Raises:
        HTTPException: If application is not found
    """
    if app_name not in registered_apps:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_name}' not found",
        )
    
    del registered_apps[app_name]
    logger.info(f"Unregistered application: {app_name}")


@router.patch(
    "/{app_name}/toggle",
    response_model=RegisteredApp,
    responses={
        404: {"model": ErrorResponse, "description": "Application not found"},
    },
)
async def toggle_application_status(app_name: str) -> RegisteredApp:
    """
    Toggle application active status.
    
    Args:
        app_name: Name of the application
        
    Returns:
        Updated application details
        
    Raises:
        HTTPException: If application is not found
    """
    if app_name not in registered_apps:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_name}' not found",
        )
    
    app = registered_apps[app_name]
    app.is_active = not app.is_active
    
    status_text = "activated" if app.is_active else "deactivated"
    logger.info(f"Application '{app_name}' {status_text}")
    
    return app
