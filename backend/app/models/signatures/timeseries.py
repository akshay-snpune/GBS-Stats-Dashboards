"""
Time-series statistic signature - For time-based metrics.

Examples: daily sales, hourly requests, monthly active users
"""

from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import Field

from app.models.signatures.base import BaseStatistic, VisualizationHint, AggregationType


class TimeInterval(str, Enum):
    """Supported time intervals for time-series data."""
    
    SECOND = "second"
    MINUTE = "minute"
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"


class TimeSeriesStatistic(BaseStatistic):
    """
    Time-series statistic for time-based metrics.
    
    Use this for metrics that change over time and need trend analysis:
    - Daily revenue
    - Hourly API requests
    - Monthly active users
    - Weekly signups
    
    Example:
        {
            "source_app": "sales-service",
            "metric_name": "daily_revenue",
            "timestamp": "2026-01-23T00:00:00Z",
            "value": 45230.50,
            "unit": "USD",
            "aggregation_type": "sum",
            "visualization_hint": "line_chart",
            "interval": "day"
        }
    """
    
    value: Annotated[
        int | float,
        Field(
            ...,
            description="Metric value at this point in time",
        ),
    ]
    
    interval: TimeInterval = Field(
        ...,
        description="Time interval for this data point",
    )
    
    aggregation_type: AggregationType = Field(
        default=AggregationType.SUM,
        description="Aggregation type for time-series (sum, avg, etc.)",
    )
    
    visualization_hint: VisualizationHint = Field(
        default=VisualizationHint.LINE_CHART,
        description="Visualization hint (typically line chart for time-series)",
    )
    
    period_start: datetime | None = Field(
        default=None,
        description="Start of the time period (if different from timestamp)",
    )
    
    period_end: datetime | None = Field(
        default=None,
        description="End of the time period (if different from timestamp)",
    )
    
    cumulative: bool = Field(
        default=False,
        description="Whether this is a cumulative value",
    )
    
    class Config:
        """Pydantic model configuration."""
        
        json_schema_extra = {
            "examples": [
                {
                    "source_app": "sales-service",
                    "metric_name": "daily_revenue",
                    "timestamp": "2026-01-23T00:00:00Z",
                    "value": 45230.50,
                    "unit": "USD",
                    "aggregation_type": "sum",
                    "visualization_hint": "line_chart",
                    "interval": "day",
                    "tags": {"region": "us-east-1"},
                },
                {
                    "source_app": "api-gateway",
                    "metric_name": "hourly_requests",
                    "timestamp": "2026-01-23T10:00:00Z",
                    "value": 3420,
                    "unit": "requests",
                    "aggregation_type": "sum",
                    "visualization_hint": "line_chart",
                    "interval": "hour",
                },
            ]
        }
