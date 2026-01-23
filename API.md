# API Documentation

## Base URL
```
http://localhost:8000/api
```

## Authentication
Currently no authentication required. (Add authentication in production)

---

## Application Registry Endpoints

### Register Application

Register a new external application for statistics collection.

**Endpoint:** `POST /api/apps/register`

**Request Body:**
```json
{
  "app_name": "user-service",
  "app_url": "https://user-service.example.com",
  "statistics_endpoint": "/api/stats",
  "description": "User management service",
  "collection_interval_minutes": 5
}
```

**Response:** `201 Created`
```json
{
  "success": true,
  "message": "Application 'user-service' registered successfully",
  "app_name": "user-service"
}
```

**Errors:**
- `409 Conflict`: Application already registered

---

### List Applications

Get all registered applications.

**Endpoint:** `GET /api/apps/`

**Response:** `200 OK`
```json
[
  {
    "app_name": "user-service",
    "app_url": "https://user-service.example.com",
    "statistics_endpoint": "/api/stats",
    "description": "User management service",
    "registered_at": "2026-01-23T10:00:00Z",
    "last_collected": null,
    "is_active": true,
    "collection_interval_minutes": 5
  }
]
```

---

### Get Application Details

Get details of a specific application.

**Endpoint:** `GET /api/apps/{app_name}`

**Response:** `200 OK`
```json
{
  "app_name": "user-service",
  "app_url": "https://user-service.example.com",
  "statistics_endpoint": "/api/stats",
  "description": "User management service",
  "registered_at": "2026-01-23T10:00:00Z",
  "last_collected": "2026-01-23T10:05:00Z",
  "is_active": true,
  "collection_interval_minutes": 5
}
```

**Errors:**
- `404 Not Found`: Application not found

---

### Toggle Application Status

Activate or deactivate an application.

**Endpoint:** `PATCH /api/apps/{app_name}/toggle`

**Response:** `200 OK`
```json
{
  "app_name": "user-service",
  "is_active": false,
  ...
}
```

---

### Unregister Application

Remove an application from the registry.

**Endpoint:** `DELETE /api/apps/{app_name}`

**Response:** `204 No Content`

---

## Statistics Endpoints

### Ingest Statistics

Submit statistics data to the platform.

**Endpoint:** `POST /api/stats/ingest`

**Request Body:**
```json
{
  "statistics": [
    {
      "source_app": "user-service",
      "metric_name": "active_users",
      "timestamp": "2026-01-23T10:00:00Z",
      "value": 1250,
      "unit": "users",
      "aggregation_type": "sum",
      "visualization_hint": "kpi_card",
      "tags": {
        "environment": "production"
      }
    },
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
  ]
}
```

**Response:** `201 Created`
```json
{
  "success": true,
  "message": "Ingested 2 statistics",
  "ingested_count": 2,
  "failed_count": 0
}
```

---

### Get Raw Statistics

Retrieve raw statistics with filtering and pagination.

**Endpoint:** `GET /api/stats/raw`

**Query Parameters:**
- `source_app` (optional): Filter by source application
- `metric_name` (optional): Filter by metric name
- `limit` (optional, default: 100): Maximum results
- `offset` (optional, default: 0): Results offset

**Example:**
```
GET /api/stats/raw?source_app=user-service&limit=50
```

**Response:** `200 OK`
```json
[
  {
    "source_app": "user-service",
    "metric_name": "active_users",
    "timestamp": "2026-01-23T10:00:00Z",
    "value": 1250,
    "unit": "users",
    "aggregation_type": "sum",
    "visualization_hint": "kpi_card",
    "tags": {},
    "metadata": {}
  }
]
```

---

### Get Aggregated Statistics

Get statistics aggregated over time windows.

**Endpoint:** `GET /api/stats/aggregated`

**Query Parameters:**
- `metric_name` (optional): Filter by metric name
- `source_app` (optional): Filter by source application
- `time_window_minutes` (optional, default: 60): Time window size

**Example:**
```
GET /api/stats/aggregated?metric_name=daily_revenue&time_window_minutes=1440
```

**Response:** `200 OK`
```json
{
  "aggregated": [
    {
      "window_start": "2026-01-23T00:00:00Z",
      "window_end": "2026-01-24T00:00:00Z",
      "statistics": {
        "daily_revenue": {
          "value": 45230.50,
          "aggregation_type": "sum",
          "count": 1,
          "unit": "USD"
        }
      }
    }
  ],
  "total_windows": 1,
  "time_window_minutes": 1440
}
```

---

### Get Dashboard Data

Get dashboard-ready summary of all statistics.

**Endpoint:** `GET /api/stats/dashboard`

**Response:** `200 OK`
```json
{
  "total_statistics": 150,
  "counters": [
    {
      "metric_name": "total_users",
      "value": 1250,
      "unit": "users",
      "source_app": "user-service"
    }
  ],
  "timeseries": [
    {
      "metric_name": "daily_revenue",
      "value": 45230.50,
      "timestamp": "2026-01-23T00:00:00Z",
      "unit": "USD",
      "source_app": "sales-service"
    }
  ],
  "categorical": [
    {
      "metric_name": "user_types",
      "categories": {
        "free": 850,
        "premium": 320,
        "enterprise": 80
      },
      "unit": "users",
      "source_app": "analytics-service"
    }
  ],
  "status": [
    {
      "metric_name": "api_health",
      "status": "healthy",
      "status_level": "success",
      "message": "All systems operational",
      "source_app": "monitoring-service"
    }
  ],
  "by_source": {
    "user-service": 45,
    "sales-service": 30,
    "analytics-service": 25
  },
  "by_metric": {
    "active_users": 20,
    "daily_revenue": 15,
    "user_types": 10
  }
}
```

---

### List Available Metrics

Get list of all available metrics and sources.

**Endpoint:** `GET /api/stats/metrics`

**Response:** `200 OK`
```json
{
  "metrics": [
    "active_users",
    "daily_revenue",
    "user_types",
    "api_health"
  ],
  "sources": [
    "user-service",
    "sales-service",
    "analytics-service",
    "monitoring-service"
  ],
  "total_metrics": 4,
  "total_sources": 4
}
```

---

### Clear Statistics

Clear all stored statistics (development/testing only).

**Endpoint:** `DELETE /api/stats/clear`

**Response:** `204 No Content`

---

## Statistics Signature Types

### Base Statistic
All statistics must include these fields:
```json
{
  "source_app": "string",
  "metric_name": "string",
  "timestamp": "ISO 8601 datetime",
  "value": "any",
  "unit": "string",
  "aggregation_type": "sum|avg|count|min|max|last|first",
  "visualization_hint": "line_chart|bar_chart|pie_chart|kpi_card|table|status_badge|gauge",
  "tags": {},
  "metadata": {}
}
```

### Counter Statistic
For simple counters:
```json
{
  "source_app": "user-service",
  "metric_name": "total_users",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 1250,
  "unit": "users",
  "aggregation_type": "sum",
  "visualization_hint": "kpi_card",
  "increment": 10
}
```

### Time Series Statistic
For time-based metrics:
```json
{
  "source_app": "sales-service",
  "metric_name": "hourly_sales",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 3420.50,
  "unit": "USD",
  "aggregation_type": "sum",
  "visualization_hint": "line_chart",
  "interval": "hour"
}
```

### Categorical Statistic
For distribution data:
```json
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

### Status Statistic
For health indicators:
```json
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
```

---

## Error Responses

All errors follow this format:
```json
{
  "error": "Error type",
  "detail": "Detailed error message",
  "timestamp": "2026-01-23T10:00:00Z"
}
```

**HTTP Status Codes:**
- `200 OK`: Success
- `201 Created`: Resource created
- `204 No Content`: Success with no response body
- `400 Bad Request`: Invalid request data
- `404 Not Found`: Resource not found
- `409 Conflict`: Resource conflict
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

---

## Rate Limiting

No rate limiting currently implemented. Add rate limiting in production.

## Pagination

Endpoints supporting pagination use `limit` and `offset` parameters:
```
GET /api/stats/raw?limit=50&offset=100
```

---

## OpenAPI Documentation

Interactive API documentation available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
