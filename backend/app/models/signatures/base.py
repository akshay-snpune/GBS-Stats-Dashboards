"""
Base statistics signature - All statistics inherit from this.

This defines the core contract that external applications must follow
when reporting statistics to the aggregation platform.
"""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class AggregationType(str, Enum):
    """Supported aggregation types for statistics."""
    
    SUM = "sum"
    AVERAGE = "avg"
    COUNT = "count"
    MIN = "min"
    MAX = "max"
    LAST = "last"
    FIRST = "first"


class VisualizationHint(str, Enum):
    """Suggested visualization types for statistics."""
    
    LINE_CHART = "line_chart"
    BAR_CHART = "bar_chart"
    PIE_CHART = "pie_chart"
    KPI_CARD = "kpi_card"
    TABLE = "table"
    STATUS_BADGE = "status_badge"
    GAUGE = "gauge"


class BaseStatistic(BaseModel):
    """
    Base statistics signature that all statistics must follow.
    
    This is the core contract for the statistics aggregation platform.
    External applications must implement this interface when reporting metrics.
    
    Attributes:
        source_app: Unique identifier for the source application
        metric_name: Name of the metric being reported
        timestamp: ISO 8601 timestamp of when the metric was recorded
        value: The metric value (can be numeric or other types)
        unit: Unit of measurement (e.g., "users", "requests", "USD")
        aggregation_type: How this metric should be aggregated
        visualization_hint: Suggested visualization type for dashboards
        tags: Optional key-value pairs for filtering and grouping
        metadata: Optional additional context
    """
    
    source_app: str = Field(
        ...,
        description="Unique identifier for the source application",
        min_length=1,
        max_length=100,
        examples=["user-service", "payment-gateway"],
    )
    
    metric_name: str = Field(
        ...,
        description="Name of the metric being reported",
        min_length=1,
        max_length=200,
        examples=["total_users", "daily_revenue", "error_count"],
    )
    
    timestamp: datetime = Field(
        ...,
        description="ISO 8601 timestamp of when the metric was recorded",
    )
    
    value: Any = Field(
        ...,
        description="The metric value",
    )
    
    unit: str = Field(
        ...,
        description="Unit of measurement",
        max_length=50,
        examples=["users", "requests", "USD", "milliseconds"],
    )
    
    aggregation_type: AggregationType = Field(
        ...,
        description="How this metric should be aggregated over time",
    )
    
    visualization_hint: VisualizationHint = Field(
        ...,
        description="Suggested visualization type for dashboards",
    )
    
    tags: dict[str, str] = Field(
        default_factory=dict,
        description="Optional tags for filtering and grouping",
        examples=[{"environment": "production", "region": "us-east-1"}],
    )
    
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Optional additional context",
    )
    
    @field_validator("source_app", "metric_name")
    @classmethod
    def validate_identifier(cls, v: str) -> str:
        """Validate identifier format (alphanumeric, hyphens, underscores)."""
        if not v.replace("-", "").replace("_", "").replace(" ", "").isalnum():
            raise ValueError(
                "Identifiers must contain only alphanumeric characters, hyphens, and underscores"
            )
        return v
    
    class Config:
        """Pydantic model configuration."""
        
        json_schema_extra = {
            "examples": [
                {
                    "source_app": "user-service",
                    "metric_name": "total_active_users",
                    "timestamp": "2026-01-23T10:00:00Z",
                    "value": 1250,
                    "unit": "users",
                    "aggregation_type": "sum",
                    "visualization_hint": "kpi_card",
                    "tags": {"environment": "production"},
                    "metadata": {},
                }
            ]
        }
