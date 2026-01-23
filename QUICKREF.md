# Quick Reference Card

## 🚀 Quick Start (30 seconds)

```bash
# One-line start (requires Python 3.11+ and Node.js 18+)
./start.sh

# Or manual start:
# Terminal 1 - Backend
cd backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd frontend && npm install && npm run dev

# Terminal 3 - Load sample data
curl -X POST http://localhost:8000/api/stats/ingest -H "Content-Type: application/json" -d @sample_data.json
```

Open: http://localhost:5173

---

## 📊 API Quick Reference

### Base URL
```
http://localhost:8000/api
```

### Register App
```bash
curl -X POST http://localhost:8000/api/apps/register \
  -H "Content-Type: application/json" \
  -d '{"app_name":"my-app","app_url":"http://localhost:5000","statistics_endpoint":"/stats"}'
```

### Ingest Statistics
```bash
curl -X POST http://localhost:8000/api/stats/ingest \
  -H "Content-Type: application/json" \
  -d '{"statistics":[{"source_app":"my-app","metric_name":"users","timestamp":"2026-01-23T10:00:00Z","value":1250,"unit":"users","aggregation_type":"sum","visualization_hint":"kpi_card"}]}'
```

### Get Dashboard
```bash
curl http://localhost:8000/api/stats/dashboard
```

### Get Raw Stats
```bash
curl "http://localhost:8000/api/stats/raw?source_app=my-app&limit=50"
```

---

## 📦 Statistic Types Cheat Sheet

### Counter (KPI Card)
```json
{
  "source_app": "my-app",
  "metric_name": "total_users",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 1250,
  "unit": "users",
  "aggregation_type": "sum",
  "visualization_hint": "kpi_card"
}
```

### Time Series (Line Chart)
```json
{
  "source_app": "my-app",
  "metric_name": "daily_revenue",
  "timestamp": "2026-01-23T10:00:00Z",
  "value": 45230.50,
  "unit": "USD",
  "aggregation_type": "sum",
  "visualization_hint": "line_chart",
  "interval": "day"
}
```

### Categorical (Pie/Bar Chart)
```json
{
  "source_app": "my-app",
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

### Status (Badge)
```json
{
  "source_app": "my-app",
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

---

## 🔧 Common Commands

### Backend
```bash
# Start server
uvicorn app.main:app --reload

# Different port
uvicorn app.main:app --port 8001

# Check health
curl http://localhost:8000/health

# View API docs
open http://localhost:8000/docs
```

### Frontend
```bash
# Development
npm run dev

# Build
npm run build

# Preview production build
npm run preview

# Type check
npx vue-tsc --noEmit
```

### Testing
```bash
# Load sample data
curl -X POST http://localhost:8000/api/stats/ingest \
  -H "Content-Type: application/json" \
  -d @sample_data.json

# Clear all statistics
curl -X DELETE http://localhost:8000/api/stats/clear

# List metrics
curl http://localhost:8000/api/stats/metrics
```

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Port 8000 in use | `uvicorn app.main:app --port 8001` |
| ModuleNotFoundError | `pip install -r requirements.txt` |
| CORS errors | Already configured for localhost:5173 |
| Cannot find module 'vue' | `npm install` |
| Charts not showing | Check browser console, verify data format |
| Backend not responding | Check `backend.log` |

---

## 📁 Project Structure

```
GBS-Stats-Dashboards/
├── backend/              # FastAPI
│   ├── app/
│   │   ├── api/routes/  # Endpoints
│   │   ├── models/      # Data models
│   │   ├── services/    # Business logic
│   │   └── main.py      # Entry point
│   └── requirements.txt
│
├── frontend/             # Vue 3
│   ├── src/
│   │   ├── components/  # UI components
│   │   ├── views/       # Pages
│   │   ├── services/    # API client
│   │   └── models/      # TypeScript types
│   └── package.json
│
├── sample_data.json      # Test data
├── start.sh              # Quick start
└── README.md             # Documentation
```

---

## 🎨 Visualization Mapping

| Statistic Type | Default Visualization |
|----------------|----------------------|
| Counter | KPI Card |
| Time Series | Line Chart |
| Categorical | Pie Chart + Bar Chart |
| Status | Status Badge |

---

## 📝 Environment Variables

Create `.env` in backend/:
```env
DEBUG=True
MAX_STATISTICS_PER_REQUEST=1000
DEFAULT_AGGREGATION_WINDOW_MINUTES=60
EXTERNAL_APP_TIMEOUT_SECONDS=30
```

---

## 🔗 URLs

- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Frontend**: http://localhost:5173

---

## 📚 Documentation

- `README.md` - Project overview
- `API.md` - Complete API reference
- `INTEGRATION.md` - Integration guide with examples
- `TESTING.md` - Testing instructions
- `BUGFIXES.md` - Bug fixes applied
- `COMMITS.md` - Commit conventions

---

## 🚦 Status Levels

| Level | Color | Use Case |
|-------|-------|----------|
| success | Green | Healthy, operational |
| info | Blue | Informational |
| warning | Orange | Degraded, attention needed |
| error | Red | Error state |
| critical | Dark Red | Critical failure |

---

## 📊 Aggregation Types

| Type | Description | Use For |
|------|-------------|---------|
| sum | Sum all values | Totals, counters |
| avg | Average values | Rates, percentages |
| count | Count occurrences | Frequencies |
| min | Minimum value | Lowest point |
| max | Maximum value | Peak usage |
| last | Most recent value | Current state |
| first | First value | Initial state |

---

## 🎯 Best Practices

1. **Use meaningful metric names**: `active_users` not `users1`
2. **Include tags for filtering**: `environment`, `region`
3. **Batch statistics**: Send multiple in one request
4. **Use ISO 8601 timestamps**: `2026-01-23T10:00:00Z`
5. **Choose appropriate aggregation**: `sum` for totals, `avg` for rates
6. **Handle errors gracefully**: Catch and log failures
7. **Monitor memory usage**: Clear old statistics periodically

---

## ⚡ Performance Tips

- Batch statistics (up to 1000 per request)
- Use appropriate time windows for aggregation
- Filter by source_app or metric_name when possible
- Enable auto-refresh only when needed
- Limit chart data points (time series)

---

## 🔐 Security Notes

**Current**: No authentication (development only)

**Production TODO**:
- Add API key authentication
- Implement rate limiting
- Use HTTPS
- Add CORS whitelist
- Validate input strictly
- Add request logging
- Use environment variables for secrets
