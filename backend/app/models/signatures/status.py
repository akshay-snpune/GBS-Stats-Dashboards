"""
Status statistic signature - For health and state indicators.

Examples: service health, deployment status, system alerts
"""

from enum import Enum

from pydantic import Field

from app.models.signatures.base import BaseStatistic, VisualizationHint, AggregationType


class StatusLevel(str, Enum):
    """Status severity levels."""
    
    SUCCESS = "success"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class StatusStatistic(BaseStatistic):
    """
    Status statistic for health and state indicators.
    
    Use this for metrics that represent system/service state:
    - Service health status
    - Deployment status
    - System alerts
    - Connection status
    - Operational state
    
    Example:
        {
            "source_app": "monitoring-service",
            "metric_name": "service_health",
            "timestamp": "2026-01-23T10:00:00Z",
            "status": "healthy",
            "status_level": "success",
            "message": "All systems operational",
            "visualization_hint": "status_badge"
        }
    """
    
    value: str = Field(
        ...,
        description="Status value (e.g., 'healthy', 'degraded', 'down')",
        alias="status",
    )
    
    status_level: StatusLevel = Field(
        ...,
        description="Status severity level",
    )
    
    message: str | None = Field(
        default=None,
        description="Optional status message or description",
        max_length=500,
    )
    
    aggregation_type: AggregationType = Field(
        default=AggregationType.LAST,
        description="Aggregation type (typically 'last' for status)",
    )
    
    visualization_hint: VisualizationHint = Field(
        default=VisualizationHint.STATUS_BADGE,
        description="Visualization hint (typically status_badge)",
    )
    
    unit: str = Field(
        default="status",
        description="Unit is typically 'status' for status statistics",
    )
    
    related_metrics: dict[str, float] | None = Field(
        default=None,
        description="Optional: related metrics (e.g., response_time, error_rate)",
    )
    
    threshold_config: dict[str, float] | None = Field(
        default=None,
        description="Optional: threshold configuration for status determination",
    )
    
    def is_healthy(self) -> bool:
        """Check if status indicates healthy state."""
        return self.status_level in (StatusLevel.SUCCESS, StatusLevel.INFO)
    
    def is_critical(self) -> bool:
        """Check if status is critical."""
        return self.status_level == StatusLevel.CRITICAL
    
    class Config:
        """Pydantic model configuration."""
        
        populate_by_name = True
        
        json_schema_extra = {
            "examples": [
                {
                    "source_app": "monitoring-service",
                    "metric_name": "api_gateway_health",
                    "timestamp": "2026-01-23T10:00:00Z",
                    "status": "healthy",
                    "status_level": "success",
                    "message": "All systems operational",
                    "unit": "status",
                    "aggregation_type": "last",
                    "visualization_hint": "status_badge",
                    "related_metrics": {
                        "response_time_ms": 45.2,
                        "error_rate": 0.001,
                    },
                },
                {
                    "source_app": "deployment-service",
                    "metric_name": "deployment_status",
                    "timestamp": "2026-01-23T10:15:00Z",
                    "status": "in_progress",
                    "status_level": "info",
                    "message": "Deploying version 2.3.1 to production",
                    "unit": "status",
                    "aggregation_type": "last",
                    "visualization_hint": "status_badge",
                    "metadata": {
                        "version": "2.3.1",
                        "environment": "production",
                        "progress": 65,
                    },
                },
            ]
        }
