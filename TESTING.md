# Testing Guide

## Backend Tests

### Prerequisites
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Test Signature Models

Create a test file `test_basic.py`:

```python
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

# Test Counter
counter = CounterStatistic(
    source_app="test-app",
    metric_name="total_users",
    timestamp=datetime.now(timezone.utc),
    value=1250,
    unit="users",
    aggregation_type=AggregationType.SUM,
    visualization_hint=VisualizationHint.KPI_CARD
)
print(f"Counter: {counter.metric_name} = {counter.value}")

# Test Categorical with alias
categorical = CategoricalStatistic(
    source_app="test-app",
    metric_name="user_types",
    timestamp=datetime.now(timezone.utc),
    categories={"free": 850, "premium": 320},
    unit="users",
    aggregation_type=AggregationType.COUNT,
    visualization_hint=VisualizationHint.PIE_CHART
)
print(f"Categorical: {categorical.value}")

# Test Status with alias
status = StatusStatistic(
    source_app="test-app",
    metric_name="health",
    timestamp=datetime.now(timezone.utc),
    status="healthy",
    status_level=StatusLevel.SUCCESS,
    message="All good"
)
print(f"Status: {status.value}")
```

Run: `python test_basic.py`

### Test API Endpoints

Start the server:
```bash
uvicorn app.main:app --reload
```

Test endpoints:

**1. Health Check**
```bash
curl http://localhost:8000/health
```

**2. Register Application**
```bash
curl -X POST http://localhost:8000/api/apps/register \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "test-service",
    "app_url": "http://localhost:5000",
    "statistics_endpoint": "/api/stats",
    "description": "Test service"
  }'
```

**3. Ingest Statistics**
```bash
curl -X POST http://localhost:8000/api/stats/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "statistics": [
      {
        "source_app": "test-service",
        "metric_name": "active_users",
        "timestamp": "2026-01-23T10:00:00Z",
        "value": 1250,
        "unit": "users",
        "aggregation_type": "sum",
        "visualization_hint": "kpi_card"
      }
    ]
  }'
```

**4. Get Dashboard Data**
```bash
curl http://localhost:8000/api/stats/dashboard
```

**5. Get Raw Statistics**
```bash
curl http://localhost:8000/api/stats/raw?source_app=test-service
```

## Frontend Tests

### Prerequisites
```bash
cd frontend
npm install
```

### Development Server
```bash
npm run dev
```

Visit: http://localhost:5173

### Type Checking
```bash
npm run build
```

This will run TypeScript type checking via `vue-tsc`.

### Manual Tests

1. **Empty State**: Open dashboard with no data
2. **Data Display**: After ingesting statistics via backend API
3. **Auto-refresh**: Wait 30 seconds to see auto-refresh
4. **Responsive**: Resize browser window

## Integration Test

Complete end-to-end test:

### 1. Start Backend
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

### 2. Start Frontend
```bash
cd frontend
npm run dev
```

### 3. Ingest Sample Data
```bash
curl -X POST http://localhost:8000/api/stats/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "statistics": [
      {
        "source_app": "user-service",
        "metric_name": "total_users",
        "timestamp": "2026-01-23T10:00:00Z",
        "value": 1250,
        "unit": "users",
        "aggregation_type": "sum",
        "visualization_hint": "kpi_card"
      },
      {
        "source_app": "sales-service",
        "metric_name": "daily_revenue",
        "timestamp": "2026-01-23T10:00:00Z",
        "value": 45230.50,
        "unit": "USD",
        "aggregation_type": "sum",
        "visualization_hint": "line_chart",
        "interval": "day"
      },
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
      },
      {
        "source_app": "monitoring-service",
        "metric_name": "api_health",
        "timestamp": "2026-01-23T10:00:00Z",
        "status": "healthy",
        "status_level": "success",
        "message": "All systems operational",
        "unit": "status",
        "aggregation_type": "last",
        "visualization_hint": "status_badge"
      }
    ]
  }'
```

### 4. View Dashboard
Open http://localhost:5173 and verify:
- ✓ KPI cards display counters
- ✓ Line charts show time series
- ✓ Pie/Bar charts show categorical data
- ✓ Status badges show health indicators
- ✓ Tables show source breakdown

## Common Issues & Fixes

### Backend

**Issue**: `ModuleNotFoundError: No module named 'pydantic'`
**Fix**: Install dependencies: `pip install -r requirements.txt`

**Issue**: Port 8000 already in use
**Fix**: Use different port: `uvicorn app.main:app --port 8001`

**Issue**: CORS errors
**Fix**: Already configured in `main.py` for localhost:5173

### Frontend

**Issue**: `Cannot find module 'vue'`
**Fix**: Install dependencies: `npm install`

**Issue**: Chart.js not displaying
**Fix**: Check browser console for errors, ensure data format is correct

**Issue**: API calls failing
**Fix**: Verify backend is running on port 8000

## Bug Fixes Applied

### Backend
1. ✅ Added `populate_by_name=True` to CategoricalStatistic and StatusStatistic for Pydantic v2 alias support
2. ✅ Updated `datetime.utcnow()` to `datetime.now(timezone.utc)` for Python 3.11+ compatibility
3. ✅ Improved statistic type detection in ingestion endpoint

### Frontend
4. ✅ Fixed DashboardView.vue mixing Composition API with Options API
5. ✅ Moved helper functions from Options API methods to Composition API functions
6. ✅ Removed unused imports (ref, onMounted, watch) from LineChart.vue

## Performance Tests

### Load Test Backend
```bash
# Install Apache Bench
brew install httpd  # macOS

# Test ingestion endpoint
ab -n 1000 -c 10 -p test_data.json -T application/json \
  http://localhost:8000/api/stats/ingest
```

### Monitor Memory Usage
```bash
# Backend
ps aux | grep uvicorn

# Frontend dev server
ps aux | grep vite
```

## Automated Testing (Future)

Add to backend:
- pytest for unit tests
- pytest-asyncio for async tests
- httpx for API tests

Add to frontend:
- Vitest for unit tests
- @vue/test-utils for component tests
- Cypress for e2e tests
