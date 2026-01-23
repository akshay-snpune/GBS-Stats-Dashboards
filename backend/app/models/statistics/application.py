"""
Application registry model - Stores registered external applications.
"""

from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class RegisteredApp(BaseModel):
    """
    Model representing a registered external application.
    
    External applications register themselves to participate in
    statistics aggregation.
    """
    
    app_name: str = Field(
        ...,
        description="Unique application name",
        min_length=1,
        max_length=100,
    )
    
    app_url: HttpUrl = Field(
        ...,
        description="Base URL of the application",
    )
    
    statistics_endpoint: str = Field(
        ...,
        description="Relative path to statistics endpoint",
        examples=["/api/stats", "/metrics"],
    )
    
    description: Optional[str] = Field(
        default=None,
        description="Application description",
        max_length=500,
    )
    
    registered_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Registration timestamp",
    )
    
    last_collected: Optional[datetime] = Field(
        default=None,
        description="Last successful statistics collection timestamp",
    )
    
    is_active: bool = Field(
        default=True,
        description="Whether the application is actively being polled",
    )
    
    collection_interval_minutes: int = Field(
        default=5,
        description="How often to collect statistics (in minutes)",
        ge=1,
        le=1440,
    )
    
    class Config:
        """Pydantic model configuration."""
        
        json_schema_extra = {
            "examples": [
                {
                    "app_name": "user-service",
                    "app_url": "https://user-service.example.com",
                    "statistics_endpoint": "/api/stats",
                    "description": "User management service",
                    "collection_interval_minutes": 5,
                }
            ]
        }
