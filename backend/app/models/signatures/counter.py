"""
Counter statistic signature - For simple counters and totals.

Examples: total users, total requests, total errors, total sales
"""

from typing import Annotated

from pydantic import Field

from app.models.signatures.base import BaseStatistic, VisualizationHint, AggregationType


class CounterStatistic(BaseStatistic):
    """
    Counter statistic for simple counts and totals.
    
    Use this for metrics that represent cumulative counts or totals:
    - Total users registered
    - Total API requests made
    - Total errors encountered
    - Total products sold
    
    Example:
        {
            "source_app": "user-service",
            "metric_name": "total_users",
            "timestamp": "2026-01-23T10:00:00Z",
            "value": 1250,
            "unit": "users",
            "aggregation_type": "sum",
            "visualization_hint": "kpi_card"
        }
    """
    
    value: Annotated[
        int | float,
        Field(
            ...,
            description="Counter value (must be numeric)",
            ge=0,
        ),
    ]
    
    aggregation_type: AggregationType = Field(
        default=AggregationType.SUM,
        description="Aggregation type (typically sum for counters)",
    )
    
    visualization_hint: VisualizationHint = Field(
        default=VisualizationHint.KPI_CARD,
        description="Visualization hint (typically KPI card for counters)",
    )
    
    increment: int | float | None = Field(
        default=None,
        description="Optional: increment value if reporting delta instead of total",
    )
    
    class Config:
        """Pydantic model configuration."""
        
        json_schema_extra = {
            "examples": [
                {
                    "source_app": "user-service",
                    "metric_name": "total_users",
                    "timestamp": "2026-01-23T10:00:00Z",
                    "value": 1250,
                    "unit": "users",
                    "aggregation_type": "sum",
                    "visualization_hint": "kpi_card",
                    "tags": {"environment": "production"},
                },
                {
                    "source_app": "api-gateway",
                    "metric_name": "total_requests",
                    "timestamp": "2026-01-23T10:05:00Z",
                    "value": 45230,
                    "unit": "requests",
                    "aggregation_type": "sum",
                    "visualization_hint": "kpi_card",
                    "increment": 150,
                },
            ]
        }
