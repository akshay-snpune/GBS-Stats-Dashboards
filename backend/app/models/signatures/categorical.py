"""
Categorical statistic signature - For distribution data.

Examples: user types, product categories, traffic sources
"""

from typing import Annotated

from pydantic import Field, field_validator

from app.models.signatures.base import BaseStatistic, VisualizationHint, AggregationType


class CategoricalStatistic(BaseStatistic):
    """
    Categorical statistic for distribution data.
    
    Use this for metrics that represent distributions across categories:
    - User types (free, premium, enterprise)
    - Product categories
    - Traffic sources
    - Error types
    - Geographic distribution
    
    Example:
        {
            "source_app": "analytics-service",
            "metric_name": "user_types",
            "timestamp": "2026-01-23T10:00:00Z",
            "categories": {
                "free": 850,
                "premium": 320,
                "enterprise": 80
            },
            "unit": "users",
            "aggregation_type": "count",
            "visualization_hint": "pie_chart"
        }
    """
    
    value: Annotated[
        dict[str, int | float],
        Field(
            ...,
            description="Category name to value mapping",
            alias="categories",
        ),
    ]
    
    aggregation_type: AggregationType = Field(
        default=AggregationType.COUNT,
        description="Aggregation type (typically count for categorical data)",
    )
    
    visualization_hint: VisualizationHint = Field(
        default=VisualizationHint.PIE_CHART,
        description="Visualization hint (pie_chart or bar_chart for categorical)",
    )
    
    total: int | float | None = Field(
        default=None,
        description="Optional: total across all categories",
    )
    
    top_n: int | None = Field(
        default=None,
        description="Optional: limit to top N categories",
    )
    
    @field_validator("value")
    @classmethod
    def validate_categories(cls, v: dict[str, int | float]) -> dict[str, int | float]:
        """Validate that categories are not empty and values are non-negative."""
        if not v:
            raise ValueError("Categories cannot be empty")
        
        for category, value in v.items():
            if value < 0:
                raise ValueError(f"Category '{category}' has negative value: {value}")
        
        return v
    
    def calculate_total(self) -> int | float:
        """Calculate total across all categories."""
        return sum(self.value.values())
    
    def get_top_categories(self, n: int = 5) -> dict[str, int | float]:
        """Get top N categories by value."""
        sorted_items = sorted(self.value.items(), key=lambda x: x[1], reverse=True)
        return dict(sorted_items[:n])
    
    class Config:
        """Pydantic model configuration."""
        
        populate_by_name = True
        
        json_schema_extra = {
            "examples": [
                {
                    "source_app": "analytics-service",
                    "metric_name": "user_types",
                    "timestamp": "2026-01-23T10:00:00Z",
                    "categories": {
                        "free": 850,
                        "premium": 320,
                        "enterprise": 80,
                    },
                    "unit": "users",
                    "aggregation_type": "count",
                    "visualization_hint": "pie_chart",
                    "total": 1250,
                },
                {
                    "source_app": "sales-service",
                    "metric_name": "sales_by_category",
                    "timestamp": "2026-01-23T10:00:00Z",
                    "categories": {
                        "electronics": 12500.00,
                        "clothing": 8300.00,
                        "books": 3200.00,
                        "home": 5800.00,
                    },
                    "unit": "USD",
                    "aggregation_type": "sum",
                    "visualization_hint": "bar_chart",
                },
            ]
        }
