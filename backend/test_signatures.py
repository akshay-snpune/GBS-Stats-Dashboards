"""
Quick test script to verify backend functionality
"""

import sys
sys.path.insert(0, '/Users/ajt0162/Documents/Repos/GBS-Stats-Dashboards/backend')

from datetime import datetime, timezone
from app.models.signatures import (
    CounterStatistic,
    TimeSeriesStatistic,
    CategoricalStatistic,
    StatusStatistic,
    AggregationType,
    VisualizationHint,
    StatusLevel
)

def test_signatures():
    """Test all statistic signatures can be instantiated"""
    
    # Test CounterStatistic
    counter = CounterStatistic(
        source_app="test-app",
        metric_name="total_users",
        timestamp=datetime.now(timezone.utc),
        value=1250,
        unit="users",
        aggregation_type=AggregationType.SUM,
        visualization_hint=VisualizationHint.KPI_CARD
    )
    print(f"✓ CounterStatistic: {counter.metric_name} = {counter.value}")
    
    # Test TimeSeriesStatistic
    timeseries = TimeSeriesStatistic(
        source_app="test-app",
        metric_name="daily_revenue",
        timestamp=datetime.now(timezone.utc),
        value=45230.50,
        unit="USD",
        aggregation_type=AggregationType.SUM,
        visualization_hint=VisualizationHint.LINE_CHART,
        interval="day"
    )
    print(f"✓ TimeSeriesStatistic: {timeseries.metric_name} = {timeseries.value}")
    
    # Test CategoricalStatistic with 'categories' alias
    categorical = CategoricalStatistic(
        source_app="test-app",
        metric_name="user_types",
        timestamp=datetime.now(timezone.utc),
        categories={"free": 850, "premium": 320, "enterprise": 80},
        unit="users",
        aggregation_type=AggregationType.COUNT,
        visualization_hint=VisualizationHint.PIE_CHART
    )
    print(f"✓ CategoricalStatistic: {categorical.metric_name} = {categorical.value}")
    
    # Test StatusStatistic with 'status' alias
    status = StatusStatistic(
        source_app="test-app",
        metric_name="service_health",
        timestamp=datetime.now(timezone.utc),
        status="healthy",
        status_level=StatusLevel.SUCCESS,
        message="All systems operational",
        aggregation_type=AggregationType.LAST,
        visualization_hint=VisualizationHint.STATUS_BADGE
    )
    print(f"✓ StatusStatistic: {status.metric_name} = {status.value}")
    
    # Test serialization
    counter_dict = counter.model_dump()
    print(f"✓ Serialization works: {len(counter_dict)} fields")
    
    # Test JSON serialization with aliases
    categorical_json = categorical.model_dump(by_alias=True)
    assert "categories" in categorical_json, "Categories alias not working"
    print(f"✓ Categorical alias 'categories' works")
    
    status_json = status.model_dump(by_alias=True)
    assert "status" in status_json, "Status alias not working"
    print(f"✓ Status alias 'status' works")
    
    print("\n✅ All signature tests passed!")

if __name__ == "__main__":
    test_signatures()
