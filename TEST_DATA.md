# Test Data Loading Guide

## Quick Start

Load comprehensive app-wise sample statistics into your dashboard:

```bash
python load_test_data.py
```

This script loads **55 statistics** from `sample_data.json` organized across **8 different applications**.

## Applications & Metrics

### 1. User Service (8 metrics)
**KPIs:**
- Total Users: 1,250
- Active Sessions: 342

**Time Series:**
- New Signups (hourly trends): 12 → 18 → 25 → 31 → 28

**Categorical:**
- User Activity: Very Active (420), Active (530), Inactive (300)

### 2. Sales Service (6 metrics)
**KPIs:**
- Total Revenue: $171,721.50
- Total Orders: 892

**Time Series:**
- Hourly Revenue: $35k → $42k → $45k → $48k

**Categorical:**
- Sales by Category: Electronics ($12.5k), Clothing ($8.3k), Books ($3.2k), Home ($5.8k), Sports ($4.2k)

**Status:**
- Order Processing: ✓ Healthy

### 3. API Gateway (7 metrics)
**KPIs:**
- Total Requests: 45,670
- Avg Response Time: 127ms

**Time Series:**
- Requests per Minute (5 hours): 1,250 → 1,420 → 1,580 → 1,720 → 1,650

**Categorical:**
- HTTP Status Codes: 2xx (42,350), 3xx (2,120), 4xx (980), 5xx (220)

**Status:**
- Gateway Health: ✓ Healthy

### 4. Payment Service (7 metrics)
**KPIs:**
- Total Transactions: 523
- Transaction Volume: $94,520.75

**Time Series:**
- Hourly Transactions: 95 → 112 → 134 → 128 → 54

**Categorical:**
- Payment Methods: Credit Card (320), Debit Card (145), PayPal (42), Bank Transfer (16)

**Status:**
- Payment Gateway: ✓ Healthy

### 5. Inventory Service (4 metrics)
**KPIs:**
- Total Items: 8,742
- Low Stock Items: 23

**Categorical:**
- Stock by Category: Electronics (2,350), Clothing (3,420), Books (1,280), Home (892), Sports (800)

**Status:**
- Inventory Health: ⚠️ Warning (23 items below threshold)

### 6. Analytics Service (7 metrics)
**KPIs:**
- Page Views: 28,450
- Unique Visitors: 12,340

**Time Series:**
- Hourly Visitors: 2,100 → 2,850 → 3,120 → 2,980 → 1,290

**Categorical:**
- Traffic Sources: Organic (5,240), Paid (2,820), Direct (3,180), Referral (1,100)

**Status:**
- Analytics Service: ✓ Healthy

### 7. Database Service (4 metrics)
**KPIs:**
- Query Count: 125,430
- Avg Query Time: 15ms

**Categorical:**
- Connection Pool: Active (45), Idle (35), Waiting (5)

**Status:**
- Database Health: ✓ Healthy

### 8. Cache Service (4 metrics)
**KPIs:**
- Cache Hits: 89,420
- Cache Hit Rate: 94.5%

**Categorical:**
- Memory Distribution: Used (85%), Free (15%)

**Status:**
- Cache Health: ⚠️ Warning (High memory: 85%)

## View the Dashboard

After loading data, visit: http://localhost:5173

### Dashboard Modes

The dashboard now has **two viewing modes**:

#### 1. Overview Mode
- System-wide KPI summary
- All application statuses at a glance
- Statistics count by application table

#### 2. By Application Mode (Default)
- **Dedicated section for each application**
- Color-coded app headers
- Organized subsections:
  - Key Metrics (KPI cards)
  - Status Indicators
  - Trends (Line charts for time series)
  - Distribution (Pie charts for categorical data)

## Features

### App-Wise Organization
- Each application gets its own dedicated section
- Visual color coding for easy identification
- Metric count badges showing data volume

### Comprehensive Visualizations
- **KPI Cards**: Key metrics with units and colors
- **Line Charts**: Time series trends over hours
- **Pie Charts**: Category distributions
- **Status Badges**: Real-time health indicators
- **Data Tables**: Sortable metric counts

### Auto-Refresh
- Dashboard refreshes every 30 seconds
- Manual refresh button available
- Real-time updates without page reload

## Clear & Reload Data

Clear all statistics:
```bash
curl -X DELETE http://localhost:8000/api/stats/clear
```

Then reload:
```bash
python load_test_data.py
```

## API Endpoints

### View Statistics by App
```bash
curl http://localhost:8000/api/stats/by-app | jq '.'
```

### View Dashboard Summary
```bash
curl http://localhost:8000/api/stats/dashboard | jq '.'
```

### List All Apps
```bash
curl http://localhost:8000/api/stats/by-app | jq '.app_names'
```

### View Specific App
```bash
curl http://localhost:8000/api/stats/by-app | jq '.apps["user-service"]'
```

## Custom Test Data

Edit `sample_data.json` to customize the test data. Each statistic should follow this structure:

```json
{
  "source_app": "your-app-name",
  "metric_name": "your_metric",
  "timestamp": "2026-01-23T12:00:00Z",
  "value": 100,
  "unit": "items",
  "aggregation_type": "sum",
  "visualization_hint": "kpi_card"
}
```

### Visualization Types

- `kpi_card`: Single value KPI display
- `line_chart`: Time series with `interval` field
- `pie_chart`: Categorical data with `categories` field
- `status_badge`: Status with `status`, `status_level`, and `message` fields

## Requirements

- Backend running on http://localhost:8000
- Frontend running on http://localhost:5173
- Python environment with httpx installed

## Troubleshooting

**Connection Error**: Ensure backend is running:
```bash
./start.sh
```

**No Data Showing**: 
1. Check browser console for errors
2. Verify API connection: `curl http://localhost:8000/api/stats/by-app`
3. Reload test data: `python load_test_data.py`

**App sections not showing**:
1. Switch to "By Application" mode using the toggle
2. Refresh the page
3. Check that data was loaded successfully
