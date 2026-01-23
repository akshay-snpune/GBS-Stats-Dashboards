"""
Statistics API routes.

Endpoints for ingesting, retrieving, and aggregating statistics.
"""

from typing import List, Any, Dict

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas import (
    StatisticsIngestRequest,
    StatisticsIngestResponse,
    ErrorResponse,
)
from app.models.signatures import (
    BaseStatistic,
    CounterStatistic,
    TimeSeriesStatistic,
    CategoricalStatistic,
    StatusStatistic,
)
from app.services.aggregators import statistics_aggregator
from app.utils.logger import setup_logger

logger = setup_logger(__name__)
router = APIRouter()

# In-memory storage (in production, use a database or time-series DB)
statistics_store: List[BaseStatistic] = []


@router.post(
    "/ingest",
    response_model=StatisticsIngestResponse,
    status_code=status.HTTP_201_CREATED,
)
async def ingest_statistics(
    request: StatisticsIngestRequest,
) -> StatisticsIngestResponse:
    """
    Ingest statistics from external sources.
    
    Accepts a batch of statistics following the defined signature contracts.
    
    Args:
        request: Batch of statistics to ingest
        
    Returns:
        Ingestion summary
    """
    ingested_count = 0
    failed_count = 0
    
    for stat_data in request.statistics:
        try:
            # Try to parse as specific types first, fall back to base
            stat: BaseStatistic
            
            # Determine type based on fields (checking both field names and aliases)
            if "categories" in stat_data or (stat_data.get("value") and isinstance(stat_data.get("value"), dict)):
                stat = CategoricalStatistic(**stat_data)
            elif "status" in stat_data or "status_level" in stat_data:
                stat = StatusStatistic(**stat_data)
            elif "interval" in stat_data:
                stat = TimeSeriesStatistic(**stat_data)
            elif isinstance(stat_data.get("value"), (int, float)) and ("increment" in stat_data or "counter" in stat_data.get("metric_name", "").lower()):
                stat = CounterStatistic(**stat_data)
            else:
                stat = BaseStatistic(**stat_data)
            
            statistics_store.append(stat)
            ingested_count += 1
            
        except Exception as e:
            logger.error(f"Failed to ingest statistic: {e}")
            failed_count += 1
    
    logger.info(f"Ingested {ingested_count} statistics, {failed_count} failed")
    
    return StatisticsIngestResponse(
        success=True,
        message=f"Ingested {ingested_count} statistics",
        ingested_count=ingested_count,
        failed_count=failed_count,
    )


@router.get(
    "/raw",
    response_model=List[Dict[str, Any]],
)
async def get_raw_statistics(
    source_app: str | None = Query(default=None, description="Filter by source application"),
    metric_name: str | None = Query(default=None, description="Filter by metric name"),
    limit: int = Query(default=100, ge=1, le=1000, description="Maximum results"),
    offset: int = Query(default=0, ge=0, description="Results offset"),
) -> List[Dict[str, Any]]:
    """
    Retrieve raw statistics with optional filtering.
    
    Args:
        source_app: Filter by source application
        metric_name: Filter by metric name
        limit: Maximum number of results
        offset: Results offset for pagination
        
    Returns:
        List of raw statistics
    """
    filtered_stats = statistics_store
    
    # Apply filters
    if source_app:
        filtered_stats = [s for s in filtered_stats if s.source_app == source_app]
    
    if metric_name:
        filtered_stats = [s for s in filtered_stats if s.metric_name == metric_name]
    
    # Apply pagination
    paginated_stats = filtered_stats[offset:offset + limit]
    
    # Convert to dictionaries
    return [stat.model_dump() for stat in paginated_stats]


@router.get(
    "/aggregated",
)
async def get_aggregated_statistics(
    metric_name: str | None = Query(default=None, description="Filter by metric name"),
    source_app: str | None = Query(default=None, description="Filter by source application"),
    time_window_minutes: int = Query(
        default=60,
        ge=1,
        le=1440,
        description="Time window for aggregation in minutes",
    ),
) -> Dict[str, Any]:
    """
    Get aggregated statistics over time windows.
    
    Args:
        metric_name: Filter by metric name
        source_app: Filter by source application
        time_window_minutes: Time window size in minutes
        
    Returns:
        Aggregated statistics
    """
    filtered_stats = statistics_store
    
    # Apply filters
    if source_app:
        filtered_stats = [s for s in filtered_stats if s.source_app == source_app]
    
    if metric_name:
        filtered_stats = [s for s in filtered_stats if s.metric_name == metric_name]
    
    if not filtered_stats:
        return {"aggregated": [], "total_windows": 0}
    
    # Aggregate by time window
    aggregated = statistics_aggregator.aggregate_by_time_window(
        filtered_stats,
        window_minutes=time_window_minutes,
    )
    
    return {
        "aggregated": aggregated,
        "total_windows": len(aggregated),
        "time_window_minutes": time_window_minutes,
    }


@router.get(
    "/dashboard",
)
async def get_dashboard_data() -> Dict[str, Any]:
    """
    Get dashboard-ready statistics summary.
    
    Organizes statistics by type with visualization hints for the frontend.
    
    Returns:
        Dashboard summary with categorized statistics
    """
    if not statistics_store:
        return {
            "total_statistics": 0,
            "counters": [],
            "timeseries": [],
            "categorical": [],
            "status": [],
            "by_source": {},
            "by_metric": {},
        }
    
    summary = statistics_aggregator.get_dashboard_summary(statistics_store)
    
    return summary


@router.delete(
    "/clear",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def clear_statistics() -> None:
    """
    Clear all stored statistics.
    
    Useful for testing and development.
    """
    global statistics_store
    statistics_store = []
    logger.info("Cleared all statistics")


@router.get(
    "/metrics",
)
async def list_metrics() -> Dict[str, Any]:
    """
    List all available metrics.
    
    Returns:
        Summary of available metrics and sources
    """
    metrics = set(stat.metric_name for stat in statistics_store)
    sources = set(stat.source_app for stat in statistics_store)
    
    return {
        "metrics": sorted(list(metrics)),
        "sources": sorted(list(sources)),
        "total_metrics": len(metrics),
        "total_sources": len(sources),
    }


@router.get(
    "/by-app",
)
async def get_statistics_by_app() -> Dict[str, Any]:
    """
    Get statistics organized by source application.
    
    Returns detailed breakdown of each application's statistics including
    KPIs, time series, categorical data, and status information.
    
    Returns:
        Dictionary with app names as keys and their statistics as values
    """
    if not statistics_store:
        return {"apps": {}, "total_apps": 0}
    
    apps_data: Dict[str, Any] = {}
    
    # Group statistics by source app
    for stat in statistics_store:
        app_name = stat.source_app
        
        if app_name not in apps_data:
            apps_data[app_name] = {
                "app_name": app_name,
                "total_metrics": 0,
                "kpis": [],
                "timeseries": [],
                "categorical": [],
                "status": [],
                "metrics": set(),
            }
        
        apps_data[app_name]["total_metrics"] += 1
        apps_data[app_name]["metrics"].add(stat.metric_name)
        
        # Categorize by type
        stat_dict = stat.model_dump()
        
        if hasattr(stat, 'status') and stat.status:
            # Status statistic
            apps_data[app_name]["status"].append({
                "metric_name": stat.metric_name,
                "status": stat.status,
                "status_level": stat.status_level,
                "message": getattr(stat, 'message', ''),
                "timestamp": stat.timestamp,
            })
        elif hasattr(stat, 'categories') and stat.categories:
            # Categorical statistic
            apps_data[app_name]["categorical"].append({
                "metric_name": stat.metric_name,
                "categories": stat.categories,
                "unit": stat.unit,
                "timestamp": stat.timestamp,
            })
        elif hasattr(stat, 'interval') and stat.interval:
            # Time series statistic
            apps_data[app_name]["timeseries"].append({
                "metric_name": stat.metric_name,
                "value": stat.value,
                "unit": stat.unit,
                "timestamp": stat.timestamp,
                "interval": stat.interval,
            })
        elif hasattr(stat, 'value') and stat.value is not None:
            # KPI/Counter statistic
            apps_data[app_name]["kpis"].append({
                "metric_name": stat.metric_name,
                "value": stat.value,
                "unit": stat.unit,
                "timestamp": stat.timestamp,
            })
    
    # Convert metrics set to list for JSON serialization
    for app_name in apps_data:
        apps_data[app_name]["metrics"] = sorted(list(apps_data[app_name]["metrics"]))
        apps_data[app_name]["unique_metrics"] = len(apps_data[app_name]["metrics"])
    
    return {
        "apps": apps_data,
        "total_apps": len(apps_data),
        "app_names": sorted(list(apps_data.keys())),
    }
