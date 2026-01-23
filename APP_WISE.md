# App-Wise Statistics Dashboard

## Overview

The dashboard now supports comprehensive **application-wise organization** of statistics, allowing you to view metrics grouped by source application with dedicated sections and visualizations.

## Key Features

### 📊 Two Viewing Modes

1. **Overview Mode**: System-wide summary with aggregated metrics
2. **By Application Mode**: Dedicated sections for each app (Default)

### 🎨 Per-App Sections

Each application gets its own color-coded section with:

- **Key Metrics**: KPI cards showing important values
- **Status Indicators**: Real-time health badges
- **Trend Charts**: Line charts for time-series data
- **Distribution Charts**: Pie charts for categorical data

### 🔄 Auto-Organization

Statistics are automatically organized by source application:
- `user-service`
- `sales-service`
- `api-gateway`
- `payment-service`
- `inventory-service`
- `analytics-service`
- `database-service`
- `cache-service`

## Quick Start

1. **Load Test Data**:
   ```bash
   python load_test_data.py
   ```

2. **Open Dashboard**:
   ```
   http://localhost:5173
   ```

3. **Toggle Views**:
   - Use the "Overview" / "By Application" buttons at the top
   - Default view shows all apps with their dedicated sections

## API Endpoint

### Get Statistics by Application

```bash
GET /api/stats/by-app
```

**Response Structure**:
```json
{
  "apps": {
    "user-service": {
      "app_name": "user-service",
      "total_metrics": 8,
      "unique_metrics": 3,
      "kpis": [...],
      "timeseries": [...],
      "categorical": [...],
      "status": [...]
    },
    ...
  },
  "total_apps": 8,
  "app_names": ["analytics-service", "api-gateway", ...]
}
```

## Example: User Service Dashboard Section

When you load the test data, the User Service section will show:

### Key Metrics
- Total Users: 1,250
- Active Sessions: 342

### Trends
- New Signups (hourly chart showing growth)

### Distribution
- User Activity breakdown (Very Active, Active, Inactive)

## Customization

### Add Your Own App

Edit `sample_data.json`:

```json
{
  "source_app": "my-custom-app",
  "metric_name": "custom_metric",
  "timestamp": "2026-01-23T12:00:00Z",
  "value": 100,
  "unit": "items",
  "aggregation_type": "sum",
  "visualization_hint": "kpi_card"
}
```

### Color Coding

Apps are automatically assigned colors. To customize, edit the `appColors` object in `DashboardView.vue`:

```typescript
const appColors: Record<string, string> = {
  'user-service': '#667eea',
  'sales-service': '#f093fb',
  'my-custom-app': '#YOUR_COLOR'
}
```

## Benefits

✅ **Better Organization**: Each app's metrics are grouped together  
✅ **Easy Navigation**: Quickly find specific application metrics  
✅ **Visual Clarity**: Color-coded sections for quick identification  
✅ **Comprehensive View**: See all metrics for an app in one place  
✅ **Scalable**: Easily add more applications without cluttering the UI

## See Also

- [TEST_DATA.md](TEST_DATA.md) - Detailed test data guide
- [QUICKREF.md](QUICKREF.md) - Quick reference for all features
- [API.md](API.md) - Complete API documentation
