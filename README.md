# GBS Statistics Aggregation Platform

A full-stack statistics aggregation platform designed for long-term scalability. Built with FastAPI (Python) and Vue 3 (TypeScript).

## 🏗️ Architecture Overview

### Backend (FastAPI)
- **Statistics Signatures**: Typed contracts for external applications
- **Aggregation Service**: Collects, normalizes, and aggregates statistics
- **RESTful API**: Exposes endpoints for registration, collection, and visualization

### Frontend (Vue 3 Dashboard)
- **Dynamic Visualization**: Auto-selects charts based on statistic type
- **TypeScript**: Fully typed for maintainability
- **Responsive Design**: Mobile-friendly dashboard

## 📦 Project Structure

```
GBS-Stats-Dashboards/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── main.py         # Application entry point
│   │   ├── api/            # API routes
│   │   ├── services/       # Business logic
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   └── utils/          # Utilities
│   ├── requirements.txt
│   └── README.md
│
├── frontend/               # Vue 3 dashboard
│   ├── src/
│   │   ├── components/    # Reusable UI components
│   │   ├── views/         # Page components
│   │   ├── services/      # API service layer
│   │   └── models/        # TypeScript interfaces
│   ├── package.json
│   └── README.md
│
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend will be available at: http://localhost:8000
API documentation: http://localhost:8000/docs

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

Frontend will be available at: http://localhost:5173

## 📊 Statistics Signature System

External applications must follow typed signature contracts:

### Supported Statistic Types
- **CounterStatistic**: Simple counters (e.g., total users, requests)
- **TimeSeriesStatistic**: Time-based metrics (e.g., daily sales)
- **CategoricalStatistic**: Distribution data (e.g., user types)
- **StatusStatistic**: State/health indicators (e.g., service status)

### Example Signature
```python
{
    "source_app": "my-app",
    "metric_name": "daily_users",
    "timestamp": "2026-01-23T10:00:00Z",
    "value": 1250,
    "unit": "users",
    "aggregation_type": "sum",
    "visualization_hint": "line_chart"
}
```

## 🔌 API Endpoints

### Application Registration
```
POST /api/apps/register
```

### Statistics Collection
```
GET  /api/stats/raw
GET  /api/stats/aggregated
GET  /api/stats/dashboard
```

### External App Integration
```
POST /api/stats/ingest
```

## 📈 Dashboard Features

- **Line Charts**: Time-series data visualization
- **Bar Charts**: Categorical comparisons
- **Pie Charts**: Distribution analysis
- **KPI Cards**: Real-time metrics summary
- **Tables**: Raw data exploration

## 🔧 Development

### Conventional Commits
This project strictly follows [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

Types: feat, fix, refactor, docs, chore, test, build
```

Examples:
```
feat(backend): add new aggregation algorithm
fix(frontend): resolve chart rendering issue
docs: update API endpoint documentation
```

### Code Quality
- **Backend**: Full type hints, Pydantic validation, docstrings
- **Frontend**: TypeScript strict mode, component documentation
- **Testing**: Unit tests for services and components

## 📚 Documentation

- [Backend Documentation](backend/README.md)
- [Frontend Documentation](frontend/README.md)
- [API Reference](http://localhost:8000/docs) (when running)

## 🛠️ Technology Stack

### Backend
- FastAPI
- Pydantic v2
- httpx (async HTTP)
- Python 3.11+

### Frontend
- Vue 3 (Composition API)
- TypeScript
- Vite
- Axios
- Chart.js

## 🤝 Contributing

1. Follow Conventional Commits
2. Ensure all code is typed
3. Add tests for new features
4. Update documentation

## 📝 License

MIT License
