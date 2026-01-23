# Statistics Signature Types - Complete Reference

## Overview

The GBS Statistics Dashboard supports **5 different statistic signature types**, each designed for specific types of metrics. All statistics inherit from the **BaseStatistic** contract.

---

## Table of Contents 

1. [BaseStatistic](#1-basestatistic) - Core contract for all statistics
2. [CounterStatistic](#2-counterstatistic) - Simple counters and totals
3. [TimeSeriesStatistic](#3-timeseriesstatistic) - Time-based metrics
4. [CategoricalStatistic](#4-categoricalstatistic) - Distribution data
5. [StatusStatistic](#5-statusstatistic) - Health and state indicators
6. [Quick Reference Table](#quick-reference-table)
7. [Usage Examples](#usage-examples)

---

## 1. BaseStatistic

**Purpose**: Core contract that all statistics must follow.

**Use When**: You need a simple metric that doesn't fit other specialized types.

### Required Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `source_app` | string | Unique identifier for your application | `"user-service"` |
| `metric_name` | string | Name of the metric | `"total_users"` |
| `timestamp` | datetime | ISO 8601 timestamp | `"2026-01-23T10:00:00Z"` |
| `value` | any | The metric value | `1250` |
| `unit` | string | Unit of measurement | `"users"` |
| `aggregation_type` | enum | How to aggregate | `"sum"` |
| `visualization_hint` | enum | Suggested visualization | `"kpi_card"` |

### Optional Fields

| Field | Type | Description |
|-------|------|-------------|
| `tags` | dict | Key-value pairs for filtering | `{"environment": "production"}` |
| `metadata` | dict | Additional context | `{"version": "1.0"}` |

### Aggregation Types

- `sum` - Sum values
- `avg` - Average values
- `count` - Count occurrences
- `min` - Minimum value
- `max` - Maximum value
- `last` - Last reported value
- `first` - First reported value

### Visualization Hints

- `line_chart` - Line chart for trends
- `bar_chart` - Bar chart for comparisons
- `pie_chart` - Pie chart for distributions
- `kpi_card` - Large value display
- `table` - Tabular display
- `status_badge` - Status indicator
- `gauge` - Gauge/meter display

### Sample JSON

```json
{
  "source_app": "user-service",
  "metric_name": "total_active_users",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 1250,
  "unit": "users",
  "aggregation_type": "sum",
  "visualization_hint": "kpi_card",
  "tags": {
    "environment": "production",
    "region": "us-east-1"
  },
  "metadata": {
    "version": "2.1.0"
  }
}
```

---

## 2. CounterStatistic

**Purpose**: For simple counters and totals that accumulate over time.

**Use When**: 
- Tracking total counts (users, requests, errors)
- Cumulative metrics
- Running totals

**Inherits From**: BaseStatistic

### Additional Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `value` | number | ✅ | Counter value (must be >= 0) |
| `increment` | number | ❌ | Increment if reporting delta |

### Default Values

- `aggregation_type`: `"sum"`
- `visualization_hint`: `"kpi_card"`

### Sample JSON Examples

#### Example 1: Total Users
```json
{
  "source_app": "user-service",
  "metric_name": "total_users",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 1250,
  "unit": "users",
  "aggregation_type": "sum",
  "visualization_hint": "kpi_card",
  "tags": {
    "environment": "production"
  }
}
```

#### Example 2: API Requests with Increment
```json
{
  "source_app": "api-gateway",
  "metric_name": "total_requests",
  "timestamp": "2026-01-23T10:05:00Z",
  "value": 45230,
  "unit": "requests",
  "aggregation_type": "sum",
  "visualization_hint": "kpi_card",
  "increment": 150
}
```

#### Example 3: Error Count
```json
{
  "source_app": "backend-service",
  "metric_name": "total_errors",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 23,
  "unit": "errors",
  "aggregation_type": "sum",
  "visualization_hint": "kpi_card",
  "tags": {
    "severity": "high"
  }
}
```

---

## 3. TimeSeriesStatistic

**Purpose**: For metrics that change over time and require trend analysis.

**Use When**:
- Tracking trends over time
- Hourly/daily/monthly metrics
- Performance monitoring
- Growth analysis

**Inherits From**: BaseStatistic

### Additional Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `value` | number | ✅ | Metric value at this time |
| `interval` | enum | ✅ | Time interval (see below) |
| `period_start` | datetime | ❌ | Start of time period |
| `period_end` | datetime | ❌ | End of time period |
| `cumulative` | boolean | ❌ | Is this cumulative? (default: false) |

### Time Intervals

- `second` - Per second
- `minute` - Per minute
- `hour` - Per hour
- `day` - Per day
- `week` - Per week
- `month` - Per month
- `quarter` - Per quarter
- `year` - Per year

### Default Values

- `aggregation_type`: `"sum"`
- `visualization_hint`: `"line_chart"`
- `cumulative`: `false`

### Sample JSON Examples

#### Example 1: Daily Revenue
```json
{
  "source_app": "sales-service",
  "metric_name": "daily_revenue",
  "timestamp": "2026-01-23T00:00:00Z",
  "value": 45230.50,
  "unit": "USD",
  "aggregation_type": "sum",
  "visualization_hint": "line_chart",
  "interval": "day",
  "period_start": "2026-01-23T00:00:00Z",
  "period_end": "2026-01-23T23:59:59Z"
}
```

#### Example 2: Hourly Active Users
```json
{
  "source_app": "user-service",
  "metric_name": "hourly_active_users",
  "timestamp": "2026-01-23T14:00:00Z",
  "value": 342,
  "unit": "users",
  "aggregation_type": "avg",
  "visualization_hint": "line_chart",
  "interval": "hour"
}
```

#### Example 3: Monthly Signups (Cumulative)
```json
{
  "source_app": "user-service",
  "metric_name": "monthly_signups",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 1580,
  "unit": "users",
  "aggregation_type": "sum",
  "visualization_hint": "line_chart",
  "interval": "month",
  "cumulative": true,
  "tags": {
    "plan_type": "premium"
  }
}
```

#### Example 4: Response Time Trends
```json
{
  "source_app": "api-gateway",
  "metric_name": "avg_response_time",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 127.5,
  "unit": "milliseconds",
  "aggregation_type": "avg",
  "visualization_hint": "line_chart",
  "interval": "minute"
}
```

---

## 4. CategoricalStatistic

**Purpose**: For distribution data across categories.

**Use When**:
- Showing breakdowns by category
- Distribution analysis
- Comparing categories
- Percentage calculations

**Inherits From**: BaseStatistic

### Additional Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `categories` | dict | ✅ | Category name → value mapping |
| `total` | number | ❌ | Total across all categories |
| `top_n` | number | ❌ | Limit to top N categories |

**Note**: The `categories` field uses the alias `"categories"` in JSON but is stored as `value` internally.

### Default Values

- `aggregation_type`: `"count"`
- `visualization_hint`: `"pie_chart"`

### Sample JSON Examples

#### Example 1: User Types Distribution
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
  "visualization_hint": "pie_chart",
  "total": 1250
}
```

#### Example 2: Sales by Category
```json
{
  "source_app": "sales-service",
  "metric_name": "sales_by_category",
  "timestamp": "2026-01-23T10:00:00Z",
  "categories": {
    "electronics": 12500.00,
    "clothing": 8300.00,
    "books": 3200.00,
    "home": 5800.00,
    "sports": 4200.00
  },
  "unit": "USD",
  "aggregation_type": "sum",
  "visualization_hint": "pie_chart"
}
```

#### Example 3: Traffic Sources
```json
{
  "source_app": "analytics-service",
  "metric_name": "traffic_sources",
  "timestamp": "2026-01-23T10:00:00Z",
  "categories": {
    "organic": 5240,
    "paid": 2820,
    "direct": 3180,
    "referral": 1100,
    "social": 890
  },
  "unit": "visitors",
  "aggregation_type": "count",
  "visualization_hint": "bar_chart",
  "top_n": 5
}
```

#### Example 4: HTTP Status Codes
```json
{
  "source_app": "api-gateway",
  "metric_name": "http_status_codes",
  "timestamp": "2026-01-23T10:00:00Z",
  "categories": {
    "2xx": 42350,
    "3xx": 2120,
    "4xx": 980,
    "5xx": 220
  },
  "unit": "requests",
  "aggregation_type": "count",
  "visualization_hint": "pie_chart",
  "tags": {
    "environment": "production"
  }
}
```

---

## 5. StatusStatistic

**Purpose**: For health and state indicators.

**Use When**:
- Monitoring service health
- Tracking deployment status
- System alerts
- Connection states
- Operational status

**Inherits From**: BaseStatistic

### Additional Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `status` | string | ✅ | Status value (e.g., "healthy") |
| `status_level` | enum | ✅ | Severity level (see below) |
| `message` | string | ❌ | Status message/description |
| `related_metrics` | dict | ❌ | Related metric values |
| `threshold_config` | dict | ❌ | Threshold configuration |

**Note**: The `status` field uses the alias `"status"` in JSON but is stored as `value` internally.

### Status Levels

- `success` - Healthy/operational (🟢)
- `info` - Informational (🔵)
- `warning` - Warning/degraded (🟡)
- `error` - Error state (🔴)
- `critical` - Critical failure (🔴⚠️)

### Default Values

- `aggregation_type`: `"last"`
- `visualization_hint`: `"status_badge"`
- `unit`: `"status"`

### Sample JSON Examples

#### Example 1: API Gateway Health
```json
{
  "source_app": "monitoring-service",
  "metric_name": "api_gateway_health",
  "timestamp": "2026-01-23T10:00:00Z",
  "status": "healthy",
  "status_level": "success",
  "message": "All systems operational",
  "unit": "status",
  "aggregation_type": "last",
  "visualization_hint": "status_badge",
  "related_metrics": {
    "response_time_ms": 45.2,
    "error_rate": 0.001
  }
}
```

#### Example 2: Database Health with Warning
```json
{
  "source_app": "database-service",
  "metric_name": "database_health",
  "timestamp": "2026-01-23T10:00:00Z",
  "status": "degraded",
  "status_level": "warning",
  "message": "High query time detected: 850ms avg",
  "unit": "status",
  "aggregation_type": "last",
  "visualization_hint": "status_badge",
  "related_metrics": {
    "avg_query_time_ms": 850,
    "connection_pool_usage": 0.85
  },
  "threshold_config": {
    "warning_threshold_ms": 500,
    "critical_threshold_ms": 1000
  }
}
```

#### Example 3: Deployment Status
```json
{
  "source_app": "deployment-service",
  "metric_name": "deployment_status",
  "timestamp": "2026-01-23T10:15:00Z",
  "status": "in_progress",
  "status_level": "info",
  "message": "Deploying version 2.3.1 to production",
  "unit": "status",
  "aggregation_type": "last",
  "visualization_hint": "status_badge",
  "metadata": {
    "version": "2.3.1",
    "environment": "production",
    "progress": 65
  }
}
```

#### Example 4: Cache Service Critical
```json
{
  "source_app": "cache-service",
  "metric_name": "cache_health",
  "timestamp": "2026-01-23T10:00:00Z",
  "status": "down",
  "status_level": "critical",
  "message": "Cache service unreachable - falling back to database",
  "unit": "status",
  "aggregation_type": "last",
  "visualization_hint": "status_badge",
  "related_metrics": {
    "uptime_percentage": 0.0,
    "last_successful_ping": 1674471600
  },
  "tags": {
    "alert": "true",
    "severity": "critical"
  }
}
```

---

## Quick Reference Table

| Type | Primary Use | Value Type | Key Fields | Visualization |
|------|-------------|------------|------------|---------------|
| **BaseStatistic** | Generic metrics | Any | value, unit | Any |
| **CounterStatistic** | Totals, counts | Number (>=0) | value, increment | KPI Card |
| **TimeSeriesStatistic** | Trends over time | Number | value, interval | Line Chart |
| **CategoricalStatistic** | Distributions | Dict | categories | Pie/Bar Chart |
| **StatusStatistic** | Health status | String | status, status_level | Status Badge |

---

## Usage Examples

### Complete API Request

To ingest statistics, POST to `/api/stats/ingest`:

```bash
curl -X POST http://localhost:8000/api/stats/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "statistics": [
      {
        "source_app": "user-service",
        "metric_name": "total_users",
        "timestamp": "2026-01-23T12:00:00Z",
        "value": 1250,
        "unit": "users",
        "aggregation_type": "sum",
        "visualization_hint": "kpi_card"
      },
      {
        "source_app": "sales-service",
        "metric_name": "hourly_revenue",
        "timestamp": "2026-01-23T12:00:00Z",
        "value": 8420.75,
        "unit": "USD",
        "aggregation_type": "sum",
        "visualization_hint": "line_chart",
        "interval": "hour"
      },
      {
        "source_app": "analytics-service",
        "metric_name": "user_types",
        "timestamp": "2026-01-23T12:00:00Z",
        "categories": {
          "free": 850,
          "premium": 320,
          "enterprise": 80
        },
        "unit": "users",
        "aggregation_type": "count",
        "visualization_hint": "pie_chart"
      }
    ]
  }'
```

### Python Example

```python
import httpx
from datetime import datetime, timezone

# Prepare statistics
stats = {
    "statistics": [
        # Counter
        {
            "source_app": "my-app",
            "metric_name": "total_requests",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "value": 12500,
            "unit": "requests",
            "aggregation_type": "sum",
            "visualization_hint": "kpi_card"
        },
        # Time Series
        {
            "source_app": "my-app",
            "metric_name": "hourly_users",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "value": 342,
            "unit": "users",
            "aggregation_type": "avg",
            "visualization_hint": "line_chart",
            "interval": "hour"
        },
        # Categorical
        {
            "source_app": "my-app",
            "metric_name": "browsers",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "categories": {
                "chrome": 65,
                "firefox": 20,
                "safari": 12,
                "edge": 3
            },
            "unit": "percentage",
            "aggregation_type": "count",
            "visualization_hint": "pie_chart"
        },
        # Status
        {
            "source_app": "my-app",
            "metric_name": "service_health",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "healthy",
            "status_level": "success",
            "message": "All systems operational",
            "aggregation_type": "last",
            "visualization_hint": "status_badge"
        }
    ]
}

# Send to API
response = httpx.post(
    "http://localhost:8000/api/stats/ingest",
    json=stats
)
print(response.json())
```

---

## Validation Rules

### All Statistics Must:
- ✅ Have valid `source_app` (alphanumeric, hyphens, underscores)
- ✅ Have valid `metric_name` (alphanumeric, hyphens, underscores)
- ✅ Include ISO 8601 timestamp
- ✅ Specify unit of measurement
- ✅ Include aggregation type
- ✅ Include visualization hint

### Type-Specific Rules:
- **CounterStatistic**: Value must be >= 0
- **TimeSeriesStatistic**: Must specify time interval
- **CategoricalStatistic**: Categories dict cannot be empty, values must be >= 0
- **StatusStatistic**: Must specify status_level from enum

---

## Best Practices

1. **Choose the Right Type**
   - Use CounterStatistic for simple totals
   - Use TimeSeriesStatistic for trends
   - Use CategoricalStatistic for distributions
   - Use StatusStatistic for health checks

2. **Naming Conventions**
   - Use lowercase with underscores: `total_users`
   - Be descriptive: `hourly_active_sessions` not `has`
   - Include time period in name for time series: `daily_revenue`

3. **Timestamps**
   - Always use UTC timezone
   - Use ISO 8601 format: `2026-01-23T10:00:00Z`
   - Be consistent with timestamp precision

4. **Tags and Metadata**
   - Use tags for filtering: `{"environment": "production"}`
   - Use metadata for additional context
   - Keep tag values consistent

5. **Units**
   - Be specific: `"milliseconds"` not `"ms"`
   - Use standard units: `"USD"`, `"users"`, `"requests"`
   - Be consistent across metrics

---

## See Also

- **[API.md](API.md)** - Complete API documentation
- **[TEST_DATA.md](TEST_DATA.md)** - Test data examples
- **[QUICKSTART.md](QUICKSTART.md)** - Quick start guide
- **[INTEGRATION.md](INTEGRATION.md)** - Integration guide

---

**Dashboard**: http://localhost:5173  
**API Documentation**: http://localhost:8000/docs  
**API Base URL**: http://localhost:8000/api
