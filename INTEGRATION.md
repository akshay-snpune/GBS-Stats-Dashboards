# Example: Integrating External Applications

This guide shows how external applications can integrate with the GBS Statistics Aggregation Platform.

## Overview

External applications can:
1. Register themselves with the platform
2. Push statistics via the ingestion API
3. Be polled by the platform (optional)

## Step 1: Register Your Application

```bash
curl -X POST http://localhost:8000/api/apps/register \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "my-service",
    "app_url": "https://my-service.example.com",
    "statistics_endpoint": "/api/stats",
    "description": "My awesome service",
    "collection_interval_minutes": 5
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "Application 'my-service' registered successfully",
  "app_name": "my-service"
}
```

## Step 2: Send Statistics

### Python Example

```python
import requests
from datetime import datetime

def send_statistics():
    stats = {
        "statistics": [
            {
                "source_app": "my-service",
                "metric_name": "active_users",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "value": 1250,
                "unit": "users",
                "aggregation_type": "sum",
                "visualization_hint": "kpi_card"
            },
            {
                "source_app": "my-service",
                "metric_name": "requests_per_second",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "value": 342,
                "unit": "requests",
                "aggregation_type": "avg",
                "visualization_hint": "line_chart",
                "interval": "second"
            }
        ]
    }
    
    response = requests.post(
        "http://localhost:8000/api/stats/ingest",
        json=stats
    )
    
    print(response.json())

send_statistics()
```

### Node.js Example

```javascript
const axios = require('axios');

async function sendStatistics() {
  const stats = {
    statistics: [
      {
        source_app: 'my-service',
        metric_name: 'active_users',
        timestamp: new Date().toISOString(),
        value: 1250,
        unit: 'users',
        aggregation_type: 'sum',
        visualization_hint: 'kpi_card'
      },
      {
        source_app: 'my-service',
        metric_name: 'requests_per_second',
        timestamp: new Date().toISOString(),
        value: 342,
        unit: 'requests',
        aggregation_type: 'avg',
        visualization_hint: 'line_chart',
        interval: 'second'
      }
    ]
  };
  
  const response = await axios.post(
    'http://localhost:8000/api/stats/ingest',
    stats
  );
  
  console.log(response.data);
}

sendStatistics();
```

### cURL Example

```bash
curl -X POST http://localhost:8000/api/stats/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "statistics": [
      {
        "source_app": "my-service",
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

## Step 3: Implement Statistics Endpoint (Optional)

If you want the platform to poll your service, implement this endpoint:

### Flask Example

```python
from flask import Flask, jsonify
from datetime import datetime

app = Flask(__name__)

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    # Collect your application's statistics
    stats = {
        "statistics": [
            {
                "source_app": "my-service",
                "metric_name": "active_users",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "value": get_active_user_count(),
                "unit": "users",
                "aggregation_type": "sum",
                "visualization_hint": "kpi_card"
            },
            {
                "source_app": "my-service",
                "metric_name": "cpu_usage",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "value": get_cpu_usage(),
                "unit": "percent",
                "aggregation_type": "avg",
                "visualization_hint": "gauge"
            }
        ]
    }
    return jsonify(stats)

if __name__ == '__main__':
    app.run(port=5000)
```

### Express.js Example

```javascript
const express = require('express');
const app = express();

app.get('/api/stats', (req, res) => {
  // Collect your application's statistics
  const stats = {
    statistics: [
      {
        source_app: 'my-service',
        metric_name: 'active_users',
        timestamp: new Date().toISOString(),
        value: getActiveUserCount(),
        unit: 'users',
        aggregation_type: 'sum',
        visualization_hint: 'kpi_card'
      },
      {
        source_app: 'my-service',
        metric_name: 'cpu_usage',
        timestamp: new Date().toISOString(),
        value: getCpuUsage(),
        unit: 'percent',
        aggregation_type: 'avg',
        visualization_hint: 'gauge'
      }
    ]
  };
  
  res.json(stats);
});

app.listen(5000, () => {
  console.log('Service running on port 5000');
});
```

## Complete Statistic Types

### 1. Counter Statistics

```json
{
  "source_app": "my-service",
  "metric_name": "total_requests",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 15420,
  "unit": "requests",
  "aggregation_type": "sum",
  "visualization_hint": "kpi_card"
}
```

### 2. Time Series Statistics

```json
{
  "source_app": "my-service",
  "metric_name": "hourly_revenue",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 5432.10,
  "unit": "USD",
  "aggregation_type": "sum",
  "visualization_hint": "line_chart",
  "interval": "hour"
}
```

### 3. Categorical Statistics

```json
{
  "source_app": "my-service",
  "metric_name": "user_distribution",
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

### 4. Status Statistics

```json
{
  "source_app": "my-service",
  "metric_name": "service_health",
  "timestamp": "2026-01-23T10:00:00Z",
  "status": "healthy",
  "status_level": "success",
  "message": "All systems operational",
  "unit": "status",
  "aggregation_type": "last",
  "visualization_hint": "status_badge"
}
```

## Best Practices

### 1. Use Consistent Naming
```python
# Good
metric_name = "active_users"
metric_name = "total_requests"
metric_name = "error_rate"

# Avoid
metric_name = "activeUsers"
metric_name = "TotalRequests"
metric_name = "error-rate"
```

### 2. Include Tags for Filtering
```json
{
  "source_app": "my-service",
  "metric_name": "response_time",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 45.2,
  "unit": "milliseconds",
  "aggregation_type": "avg",
  "visualization_hint": "line_chart",
  "tags": {
    "environment": "production",
    "region": "us-east-1",
    "version": "2.3.1"
  }
}
```

### 3. Batch Statistics
```python
# Good: Send multiple statistics at once
stats = {
    "statistics": [stat1, stat2, stat3, ...]
}

# Avoid: Sending one statistic per request
```

### 4. Handle Errors Gracefully
```python
import requests
from requests.exceptions import RequestException

def send_statistics(stats):
    try:
        response = requests.post(
            "http://localhost:8000/api/stats/ingest",
            json=stats,
            timeout=5
        )
        response.raise_for_status()
        return response.json()
    except RequestException as e:
        print(f"Failed to send statistics: {e}")
        # Log error, queue for retry, etc.
        return None
```

### 5. Use Appropriate Aggregation Types

| Data Type | Aggregation Type |
|-----------|------------------|
| Totals/Counts | `sum` |
| Averages | `avg` |
| Current Value | `last` |
| Peak Values | `max` |
| Minimum Values | `min` |

### 6. Schedule Regular Submissions
```python
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()
scheduler.add_job(
    send_statistics,
    'interval',
    minutes=5
)
scheduler.start()
```

## Testing Your Integration

### 1. Verify Registration
```bash
curl http://localhost:8000/api/apps/my-service
```

### 2. Check Ingested Statistics
```bash
curl http://localhost:8000/api/stats/raw?source_app=my-service
```

### 3. View Dashboard
Open: http://localhost:5173

## Troubleshooting

### Statistics Not Appearing

1. **Check registration:**
   ```bash
   curl http://localhost:8000/api/apps/
   ```

2. **Verify statistics format:**
   - All required fields present
   - Valid ISO 8601 timestamps
   - Correct aggregation_type values

3. **Check logs:**
   ```bash
   # Backend logs
   tail -f backend/logs/app.log
   ```

### Polling Not Working

1. **Verify endpoint accessibility:**
   ```bash
   curl https://your-service.example.com/api/stats
   ```

2. **Check application is active:**
   ```bash
   curl http://localhost:8000/api/apps/my-service
   ```

3. **Toggle status if needed:**
   ```bash
   curl -X PATCH http://localhost:8000/api/apps/my-service/toggle
   ```
