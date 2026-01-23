"""
Statistics API routes.

Endpoints for ingesting, retrieving, and aggregating statistics.
"""

from typing import List, Any, Dict
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Query, status, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.db.repository import StatisticRepository
from app.db.models import StatisticDB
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


@router.post(
    "/ingest",
    response_model=StatisticsIngestResponse,
    status_code=status.HTTP_201_CREATED,
)
async def ingest_statistics(
    request: StatisticsIngestRequest,
    db: Session = Depends(get_db),
) -> StatisticsIngestResponse:
    """
    Ingest statistics from external sources.
    
    Accepts a batch of statistics following the defined signature contracts.
    
    Args:
        request: Batch of statistics to ingest
        db: Database session
        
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
            
            # Save to database
            StatisticRepository.create_statistic(db, stat)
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
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    """
    Retrieve raw statistics with optional filtering.
    
    Args:
        source_app: Filter by source application
        metric_name: Filter by metric name
        limit: Maximum number of results
        offset: Results offset for pagination
        db: Database session
        
    Returns:
        List of raw statistics
    """
    # Query from database
    db_stats = StatisticRepository.get_statistics(
        db=db,
        source_app=source_app,
        metric_name=metric_name,
        limit=limit,
        offset=offset,
    )
    
    # Convert to dictionaries
    return [_db_stat_to_dict(stat) for stat in db_stats]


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
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Get aggregated statistics over time windows.
    
    Args:
        metric_name: Filter by metric name
        source_app: Filter by source application
        time_window_minutes: Time window size in minutes
        db: Database session
        
    Returns:
        Aggregated statistics
    """
    # Query statistics from database
    db_stats = StatisticRepository.get_statistics(
        db=db,
        source_app=source_app,
        metric_name=metric_name,
        limit=10000,
    )
    
    if not db_stats:
        return {"aggregated": [], "total_windows": 0}
    
    # Convert to pydantic models for aggregator
    statistics = [_db_stat_to_base_statistic(stat) for stat in db_stats]
    
    # Aggregate by time window
    aggregated = statistics_aggregator.aggregate_by_time_window(
        statistics,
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
async def get_dashboard_data(
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Get dashboard-ready statistics summary.
    
    Organizes statistics by type with visualization hints for the frontend.
    
    Args:
        db: Database session
    
    Returns:
        Dashboard summary with categorized statistics
    """
    # Get recent statistics (last 24 hours)
    end_time = datetime.now()
    start_time = end_time - timedelta(days=1)
    
    db_stats = StatisticRepository.get_statistics(
        db=db,
        start_time=start_time,
        end_time=end_time,
        limit=1000,
    )
    
    if not db_stats:
        return {
            "total_statistics": 0,
            "counters": [],
            "timeseries": [],
            "categorical": [],
            "status": [],
            "by_source": {},
            "by_metric": {},
        }
    
    # Convert to pydantic models for aggregator
    statistics = [_db_stat_to_base_statistic(stat) for stat in db_stats]
    summary = statistics_aggregator.get_dashboard_summary(statistics)
    
    return summary


@router.delete(
    "/clear",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def clear_statistics(
    db: Session = Depends(get_db),
) -> None:
    """
    Clear all stored statistics.
    
    Useful for testing and development.
    
    Args:
        db: Database session
    """
    # Delete all statistics older than now (effectively all)
    count = StatisticRepository.delete_old_statistics(db, datetime.now())
    logger.info(f"Cleared {count} statistics")


@router.get(
    "/metrics",
)
async def list_metrics(
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    List all available metrics.
    
    Args:
        db: Database session
    
    Returns:
        Summary of available metrics and sources
    """
    sources = StatisticRepository.get_all_source_apps(db)
    
    metrics_by_app = {}
    all_metrics = set()
    for source in sources:
        metrics = StatisticRepository.get_metrics_by_app(db, source)
        metrics_by_app[source] = metrics
        all_metrics.update(metrics)
    
    return {
        "metrics": sorted(list(all_metrics)),
        "sources": sorted(sources),
        "metrics_by_source": metrics_by_app,
        "total_metrics": len(all_metrics),
        "total_sources": len(sources),
    }


@router.get(
    "/by-app",
)
async def get_statistics_by_app(
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Get statistics organized by source application.
    
    Returns detailed breakdown of each application's statistics including
    KPIs, time series, categorical data, and status information.
    
    Args:
        db: Database session
    
    Returns:
        Dictionary with app names as keys and their statistics as values
    """
    # Get recent statistics (last 24 hours)
    end_time = datetime.now()
    start_time = end_time - timedelta(days=1)
    
    db_stats = StatisticRepository.get_statistics(
        db=db,
        start_time=start_time,
        end_time=end_time,
        limit=10000,
    )
    
    if not db_stats:
        return {"apps": {}, "total_apps": 0}
    
    apps_data: Dict[str, Any] = {}
    
    # Group statistics by source app
    for db_stat in db_stats:
        app_name = db_stat.source_app
        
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
        apps_data[app_name]["metrics"].add(db_stat.metric_name)
        
        # Categorize by type
        if db_stat.status:
            # Status statistic
            apps_data[app_name]["status"].append({
                "metric_name": db_stat.metric_name,
                "status": db_stat.status,
                "status_level": db_stat.status_level,
                "message": db_stat.message or '',
                "timestamp": db_stat.timestamp,
            })
        elif db_stat.json_value:
            # Categorical statistic (categories stored in json_value)
            apps_data[app_name]["categorical"].append({
                "metric_name": db_stat.metric_name,
                "categories": db_stat.json_value,
                "unit": db_stat.unit,
                "timestamp": db_stat.timestamp,
            })
        elif db_stat.interval:
            # Time series statistic
            apps_data[app_name]["timeseries"].append({
                "metric_name": db_stat.metric_name,
                "value": db_stat.numeric_value,
                "unit": db_stat.unit,
                "timestamp": db_stat.timestamp,
                "interval": db_stat.interval,
            })
        elif db_stat.numeric_value is not None:
            # KPI/Counter statistic
            apps_data[app_name]["kpis"].append({
                "metric_name": db_stat.metric_name,
                "value": db_stat.numeric_value,
                "unit": db_stat.unit,
                "timestamp": db_stat.timestamp,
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


# Helper functions

def _db_stat_to_dict(db_stat: StatisticDB) -> Dict[str, Any]:
    """Convert database statistic to dictionary."""
    result = {
        "id": db_stat.id,
        "source_app": db_stat.source_app,
        "metric_name": db_stat.metric_name,
        "timestamp": db_stat.timestamp,
        "unit": db_stat.unit,
        "aggregation_type": db_stat.aggregation_type,
        "visualization_hint": db_stat.visualization_hint,
        "created_at": db_stat.created_at,
    }
    
    # Add type-specific fields
    if db_stat.numeric_value is not None:
        result["value"] = db_stat.numeric_value
    if db_stat.string_value is not None:
        result["value"] = db_stat.string_value
    if db_stat.json_value is not None:
        result["categories"] = db_stat.json_value
    if db_stat.interval:
        result["interval"] = db_stat.interval
    if db_stat.status:
        result["status"] = db_stat.status
        result["status_level"] = db_stat.status_level
        result["message"] = db_stat.message
    if db_stat.tags:
        result["tags"] = db_stat.tags
    if db_stat.stat_metadata:
        result["metadata"] = db_stat.stat_metadata
    
    return result


def _db_stat_to_base_statistic(db_stat: StatisticDB) -> BaseStatistic:
    """Convert database statistic to BaseStatistic model."""
    # Determine value
    value = None
    if db_stat.numeric_value is not None:
        value = db_stat.numeric_value
    elif db_stat.string_value is not None:
        value = db_stat.string_value
    elif db_stat.json_value is not None:
        value = db_stat.json_value
    
    return BaseStatistic(
        source_app=db_stat.source_app,
        metric_name=db_stat.metric_name,
        timestamp=db_stat.timestamp,
        value=value if value is not None else 0,
        unit=db_stat.unit,
        aggregation_type=db_stat.aggregation_type,
        visualization_hint=db_stat.visualization_hint,
        tags=db_stat.tags,
        metadata=db_stat.metadata,
    )
