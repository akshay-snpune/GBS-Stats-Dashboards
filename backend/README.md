# Backend - FastAPI Statistics Aggregation Service

## 🏗️ Architecture

### Project Structure
```
backend/
├── app/
│   ├── main.py                      # Application entry point
│   ├── config.py                    # Configuration settings
│   ├── api/
│   │   └── routes/
│   │       ├── statistics.py        # Statistics endpoints
│   │       └── registry.py          # App registration endpoints
│   ├── services/
│   │   ├── collectors/
│   │   │   └── external_collector.py
│   │   └── aggregators/
│   │       └── statistics_aggregator.py
│   ├── models/
│   │   ├── signatures/              # Statistics signature definitions
│   │   │   ├── base.py
│   │   │   ├── counter.py
│   │   │   ├── timeseries.py
│   │   │   ├── categorical.py
│   │   │   └── status.py
│   │   └── statistics/              # Internal models
│   ├── schemas/                     # Pydantic request/response schemas
│   └── utils/
│       └── logger.py
└── requirements.txt
```

## 🚀 Getting Started

### Prerequisites
- Python 3.11 or higher
- pip or poetry

### Installation

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file (optional):
```env
DEBUG=True
```

### Running the Server

Development mode with hot reload:
```bash
uvicorn app.main:app --reload
```

Or run directly:
```bash
python -m app.main
```

Server will start at: **http://localhost:8000**

API Documentation: **http://localhost:8000/docs**

## 📊 Statistics Signatures

The core of this platform is the statistics signature system. External applications must follow these typed contracts.

### Base Signature
All statistics inherit from `BaseStatistic`:
- `source_app`: Application identifier
- `metric_name`: Name of the metric
- `timestamp`: ISO 8601 timestamp
- `value`: Numeric or categorical value
- `unit`: Unit of measurement
- `aggregation_type`: How to aggregate (sum, avg, count, etc.)
- `visualization_hint`: Suggested visualization type

### Signature Types

#### 1. CounterStatistic
Simple counters (total users, requests, errors):
```python
{
    "source_app": "user-service",
    "metric_name": "total_users",
    "timestamp": "2026-01-23T10:00:00Z",
    "value": 1250,
    "unit": "users",
    "aggregation_type": "sum",
    "visualization_hint": "kpi_card"
}
```

#### 2. TimeSeriesStatistic
Time-based metrics (daily sales, hourly requests):
```python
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
```

#### 3. CategoricalStatistic
Distribution data (user types, product categories):
```python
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
```

#### 4. StatusStatistic
Health/status indicators (service health, deployment status):
```python
{
    "source_app": "monitoring-service",
    "metric_name": "service_health",
    "timestamp": "2026-01-23T10:00:00Z",
    "status": "healthy",
    "status_level": "success",
    "message": "All systems operational",
    "visualization_hint": "status_badge"
}
```

## 🔌 API Endpoints

### Application Registry

#### Register Application
```http
POST /api/apps/register
Content-Type: application/json

{
    "app_name": "my-service",
    "app_url": "https://my-service.example.com",
    "statistics_endpoint": "/api/stats",
    "description": "My service description"
}
```

#### List Registered Applications
```http
GET /api/apps/
```

### Statistics Collection

#### Ingest Statistics
```http
POST /api/stats/ingest
Content-Type: application/json

{
    "statistics": [
        {
            "source_app": "my-app",
            "metric_name": "requests",
            "timestamp": "2026-01-23T10:00:00Z",
            "value": 1500,
            "unit": "requests",
            "aggregation_type": "sum",
            "visualization_hint": "line_chart"
        }
    ]
}
```

#### Get Raw Statistics
```http
GET /api/stats/raw?source_app=my-app&limit=100
```

#### Get Aggregated Statistics
```http
GET /api/stats/aggregated?
    aggregation_type=sum&
    time_window=1h&
    metric_name=requests
```

#### Get Dashboard Data
```http
GET /api/stats/dashboard
```

Returns statistics formatted for dashboard visualization with automatic chart type selection.

## 🛠️ Development

### Code Style
- **Type hints**: All functions must have type annotations
- **Docstrings**: Use Google-style docstrings
- **Pydantic**: Use Pydantic v2 for all schemas
- **Async**: Prefer async/await for I/O operations

### Example Service Pattern
```python
from typing import List
from app.models.signatures.base import BaseStatistic

class StatisticsService:
    """Service for statistics operations."""
    
    async def collect_statistics(
        self,
        source_app: str,
    ) -> List[BaseStatistic]:
        """
        Collect statistics from external application.
        
        Args:
            source_app: Application identifier
            
        Returns:
            List of statistics
        """
        # Implementation
        pass
```

### Testing
```bash
pytest
```

## 📝 Configuration

Environment variables (`.env`):
```env
DEBUG=True
MAX_STATISTICS_PER_REQUEST=1000
DEFAULT_AGGREGATION_WINDOW_MINUTES=60
EXTERNAL_APP_TIMEOUT_SECONDS=30
```

## 🔒 Security Considerations

- Input validation using Pydantic
- Request size limits
- Timeout configuration for external calls
- CORS properly configured

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [API Documentation](http://localhost:8000/docs) (when running)
