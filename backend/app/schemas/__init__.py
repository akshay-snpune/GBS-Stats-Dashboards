"""Request/Response schemas for the API."""

from datetime import datetime, timezone
from typing import Any, List, Optional

from pydantic import BaseModel, Field, HttpUrl


class AppRegistrationRequest(BaseModel):
    """Request schema for registering a new application."""
    
    app_name: str = Field(..., min_length=1, max_length=100)
    app_url: HttpUrl
    statistics_endpoint: str = Field(..., examples=["/api/stats", "/metrics"])
    description: Optional[str] = Field(default=None, max_length=500)
    collection_interval_minutes: int = Field(default=5, ge=1, le=1440)


class AppRegistrationResponse(BaseModel):
    """Response schema for application registration."""
    
    success: bool
    message: str
    app_name: str


class StatisticsIngestRequest(BaseModel):
    """Request schema for ingesting statistics."""
    
    statistics: List[dict[str, Any]] = Field(
        ...,
        description="List of statistics to ingest",
    )


class StatisticsIngestResponse(BaseModel):
    """Response schema for statistics ingestion."""
    
    success: bool
    message: str
    ingested_count: int
    failed_count: int


class StatisticsQueryParams(BaseModel):
    """Query parameters for statistics retrieval."""
    
    source_app: Optional[str] = None
    metric_name: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class AggregationQueryParams(BaseModel):
    """Query parameters for aggregated statistics."""
    
    metric_name: Optional[str] = None
    source_app: Optional[str] = None
    aggregation_type: Optional[str] = None
    time_window_minutes: int = Field(default=60, ge=1, le=1440)


class ErrorResponse(BaseModel):
    """Standard error response."""
    
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
