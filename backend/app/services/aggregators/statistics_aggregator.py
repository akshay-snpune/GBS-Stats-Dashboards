"""
Statistics aggregation service.

Responsible for aggregating collected statistics based on time windows
and aggregation types.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any
from collections import defaultdict

from app.models.signatures import (
    BaseStatistic,
    AggregationType,
    CounterStatistic,
    TimeSeriesStatistic,
    CategoricalStatistic,
    StatusStatistic,
)
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class StatisticsAggregator:
    """
    Service for aggregating statistics across time windows and sources.
    
    Provides various aggregation strategies based on the statistic type
    and aggregation configuration.
    """
    
    def aggregate_by_metric(
        self,
        statistics: List[BaseStatistic],
        metric_name: str | None = None,
    ) -> Dict[str, List[BaseStatistic]]:
        """
        Group statistics by metric name.
        
        Args:
            statistics: List of statistics to group
            metric_name: Optional filter for specific metric
            
        Returns:
            Dictionary mapping metric names to statistics
        """
        grouped: Dict[str, List[BaseStatistic]] = defaultdict(list)
        
        for stat in statistics:
            if metric_name and stat.metric_name != metric_name:
                continue
            grouped[stat.metric_name].append(stat)
        
        return dict(grouped)
    
    def aggregate_by_time_window(
        self,
        statistics: List[BaseStatistic],
        window_minutes: int = 60,
    ) -> List[Dict[str, Any]]:
        """
        Aggregate statistics within time windows.
        
        Args:
            statistics: List of statistics to aggregate
            window_minutes: Size of time window in minutes
            
        Returns:
            List of aggregated results per time window
        """
        if not statistics:
            return []
        
        # Group by time windows
        windows: Dict[datetime, List[BaseStatistic]] = defaultdict(list)
        
        for stat in statistics:
            # Round timestamp to window
            window_start = self._round_to_window(stat.timestamp, window_minutes)
            windows[window_start].append(stat)
        
        # Aggregate each window
        results = []
        for window_start, window_stats in sorted(windows.items()):
            aggregated = self._aggregate_window(window_stats)
            results.append({
                "window_start": window_start,
                "window_end": window_start + timedelta(minutes=window_minutes),
                "statistics": aggregated,
            })
        
        return results
    
    def aggregate_by_type(
        self,
        statistics: List[BaseStatistic],
        aggregation_type: AggregationType,
    ) -> float | int | str | Dict[str, Any]:
        """
        Aggregate statistics using specified aggregation type.
        
        Args:
            statistics: List of statistics to aggregate
            aggregation_type: Type of aggregation to perform
            
        Returns:
            Aggregated value
        """
        if not statistics:
            return 0
        
        numeric_values: List[float] = []
        
        for stat in statistics:
            if isinstance(stat.value, (int, float)):
                numeric_values.append(float(stat.value))
        
        if not numeric_values:
            return 0
        
        if aggregation_type == AggregationType.SUM:
            return sum(numeric_values)
        elif aggregation_type == AggregationType.AVERAGE:
            return sum(numeric_values) / len(numeric_values)
        elif aggregation_type == AggregationType.COUNT:
            return len(numeric_values)
        elif aggregation_type == AggregationType.MIN:
            return min(numeric_values)
        elif aggregation_type == AggregationType.MAX:
            return max(numeric_values)
        elif aggregation_type == AggregationType.LAST:
            return numeric_values[-1] if numeric_values else 0
        elif aggregation_type == AggregationType.FIRST:
            return numeric_values[0] if numeric_values else 0
        
        return 0
    
    def aggregate_categorical(
        self,
        statistics: List[CategoricalStatistic],
    ) -> Dict[str, float]:
        """
        Aggregate categorical statistics by summing category values.
        
        Args:
            statistics: List of categorical statistics
            
        Returns:
            Dictionary with summed category values
        """
        aggregated: Dict[str, float] = defaultdict(float)
        
        for stat in statistics:
            for category, value in stat.value.items():
                aggregated[category] += float(value)
        
        return dict(aggregated)
    
    def get_dashboard_summary(
        self,
        statistics: List[BaseStatistic],
    ) -> Dict[str, Any]:
        """
        Create a dashboard-ready summary of statistics.
        
        Groups statistics by type and prepares visualization hints.
        
        Args:
            statistics: List of all statistics
            
        Returns:
            Dashboard summary with organized data
        """
        summary: Dict[str, Any] = {
            "total_statistics": len(statistics),
            "counters": [],
            "timeseries": [],
            "categorical": [],
            "status": [],
            "by_source": defaultdict(int),
            "by_metric": defaultdict(int),
        }
        
        for stat in statistics:
            # Count by source and metric
            summary["by_source"][stat.source_app] += 1
            summary["by_metric"][stat.metric_name] += 1
            
            # Group by type
            if isinstance(stat, CounterStatistic):
                summary["counters"].append({
                    "metric_name": stat.metric_name,
                    "value": stat.value,
                    "unit": stat.unit,
                    "source_app": stat.source_app,
                })
            elif isinstance(stat, TimeSeriesStatistic):
                summary["timeseries"].append({
                    "metric_name": stat.metric_name,
                    "value": stat.value,
                    "timestamp": stat.timestamp,
                    "unit": stat.unit,
                    "source_app": stat.source_app,
                })
            elif isinstance(stat, CategoricalStatistic):
                summary["categorical"].append({
                    "metric_name": stat.metric_name,
                    "categories": stat.value,
                    "unit": stat.unit,
                    "source_app": stat.source_app,
                })
            elif isinstance(stat, StatusStatistic):
                summary["status"].append({
                    "metric_name": stat.metric_name,
                    "status": stat.value,
                    "status_level": stat.status_level,
                    "message": stat.message,
                    "source_app": stat.source_app,
                })
        
        # Convert defaultdicts to regular dicts
        summary["by_source"] = dict(summary["by_source"])
        summary["by_metric"] = dict(summary["by_metric"])
        
        return summary
    
    def _round_to_window(
        self,
        timestamp: datetime,
        window_minutes: int,
    ) -> datetime:
        """Round timestamp down to the nearest window boundary."""
        total_minutes = timestamp.hour * 60 + timestamp.minute
        rounded_minutes = (total_minutes // window_minutes) * window_minutes
        
        return timestamp.replace(
            hour=rounded_minutes // 60,
            minute=rounded_minutes % 60,
            second=0,
            microsecond=0,
        )
    
    def _aggregate_window(
        self,
        statistics: List[BaseStatistic],
    ) -> Dict[str, Any]:
        """Aggregate all statistics in a time window."""
        if not statistics:
            return {}
        
        # Group by metric name
        by_metric = self.aggregate_by_metric(statistics)
        
        aggregated = {}
        for metric_name, stats in by_metric.items():
            if not stats:
                continue
            
            # Use the aggregation type from the first statistic
            agg_type = stats[0].aggregation_type
            value = self.aggregate_by_type(stats, agg_type)
            
            aggregated[metric_name] = {
                "value": value,
                "aggregation_type": agg_type,
                "count": len(stats),
                "unit": stats[0].unit,
            }
        
        return aggregated


# Singleton instance
statistics_aggregator = StatisticsAggregator()
