"""Services package."""

from app.services.collectors import external_collector
from app.services.aggregators import statistics_aggregator

__all__ = ["external_collector", "statistics_aggregator"]
