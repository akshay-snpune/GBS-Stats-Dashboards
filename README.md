# GBS Statistics Aggregation Platform

> Modern, TypeScript-first statistics dashboard with Node.js + Hono + Vue.js + MySQL

## 🚀 Tech Stack

### Backend
- **Runtime**: Node.js 20+
- **Framework**: Hono (Fast, lightweight web framework)
- **Language**: TypeScript 5.7+
- **Database**: MySQL 9.6+ with Prisma ORM
- **Features**:
  - Type-safe database access with Prisma
  - Fast routing with Hono
  - RESTful API endpoints
  - CORS support
  - Request logging middleware
  - Graceful shutdown

### Frontend
- **Framework**: Vue 3 (Composition API)
- **Language**: TypeScript
- **Build Tool**: Vite
- **Features**:
  - Reactive dashboard views
  - Real-time statistics visualization
  - Type-safe API integration
  - Hot module replacement (HMR)

### Database
- **Type**: MySQL 9.6.0
- **ORM**: Prisma 6.1+
- **Tables**: 
  - `statistics` - Time-series statistics data
  - `registered_apps` - External application registry

## ✅ Migration Complete

This project has been **successfully migrated from Python + FastAPI to Node.js + Hono** with:
- ✅ Full TypeScript support across backend and frontend
- ✅ All existing API endpoints maintained
- ✅ Database integration preserved (MySQL + Prisma)
- ✅ 55 test statistics loaded and verified
- ✅ All endpoints tested and working
- ✅ Performance improvements with Hono's speed

## 🎯 Quick Start

### Start Backend (Node.js + Hono)
```bash
./start-backend.sh
```

### Start Frontend (Vue 3)
```bash
cd frontend && npm run dev
```

### Access the Application
- **Frontend Dashboard**: http://localhost:5173
- **Backend API**: http://localhost:8000/api
- **Health Check**: http://localhost:8000/health

## 📚 API Endpoints

All endpoints are fully functional and tested:

- `GET /health` - Health check
- `GET /api/stats/dashboard` - Dashboard summary
- `GET /api/stats/by-app` - Statistics by application
- `GET /api/stats/raw` - Raw statistics
- `GET /api/stats/metrics` - All metrics
- `POST /api/stats/ingest` - Ingest new statistics
- `DELETE /api/stats/clear` - Clear all statistics
- `POST /api/apps/register` - Register application
- `GET /api/apps` - List applications
- `GET /api/apps/:name` - Get application details
- `DELETE /api/apps/:name` - Unregister application

## 📋 Prerequisites

- Node.js 20.x or higher
- npm 10.x or higher
- MySQL 9.6.0 or higher
- macOS, Linux, or Windows with WSL2

## 🛠️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/akshay-snpune/GBS-Stats-Dashboards.git
cd GBS-Stats-Dashboards
```

### 2. Setup Backend

```bash
cd backend-node

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env with your MySQL credentials

# Generate Prisma Client
npm run db:generate

# Push schema to database
npm run db:push

# Seed with test data (optional)
npm run db:seed

# Build TypeScript
npm run build

# Start server
npm start
```

### 3. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 📁 Project Structure

```
GBS-Stats-Dashboards/
├── backend-node/              # Node.js + Hono backend
│   ├── src/
│   │   ├── index.ts          # Application entry point
│   │   ├── config/           # Configuration
│   │   ├── db/               # Database & Prisma
│   │   ├── middleware/       # Request middleware
│   │   ├── routes/           # API routes
│   │   └── types/            # TypeScript types
│   ├── prisma/
│   │   └── schema.prisma     # Database schema
│   └── package.json
│
├── frontend/                  # Vue 3 + TypeScript frontend
│   ├── src/
│   │   ├── main.ts           # Application entry
│   │   ├── components/       # Vue components
│   │   ├── models/           # TypeScript models
│   │   ├── services/         # API services
│   │   └── views/            # Page views
│   └── package.json
│
└── start-backend.sh           # Backend startup script
```

## 🧪 Testing the API

```bash
# Health check
curl http://localhost:8000/health

# Get dashboard data
curl http://localhost:8000/api/stats/dashboard | python3 -m json.tool

# Get app statistics
curl "http://localhost:8000/api/stats/by-app?app=user-service" | python3 -m json.tool

# Ingest test data
curl -X POST http://localhost:8000/api/stats/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "statistics": [{
      "sourceApp": "test-app",
      "metricName": "test_metric",
      "timestamp": "2026-01-23T10:00:00Z",
      "value": 100,
      "unit": "count",
      "aggregationType": "counter",
      "visualizationHint": "counter"
    }]
  }'
```

## 🔧 Configuration

### Backend Environment (.env)

```env
DATABASE_URL="mysql://root:password@localhost:3306/gbs_stats"
PORT=8000
HOST=0.0.0.0
CORS_ORIGINS="http://localhost:5173,http://localhost:3000"
APP_NAME="GBS Statistics Aggregation Platform"
APP_VERSION="1.0.0"
```

## 🚀 Development

### Backend Development

```bash
cd backend-node

# Build TypeScript
npm run build

# Run production
npm start

# Database operations
npm run db:push      # Push schema changes
npm run db:generate  # Generate Prisma Client
npm run db:studio    # Open Prisma Studio
npm run db:seed      # Seed test data
```

### Frontend Development

```bash
cd frontend

# Development server with HMR
npm run dev

# Build for production
npm run build

# Type checking
npm run type-check
```

## GBS Statistics Aggregation Platform

A full-stack statistics aggregation platform designed for long-term scalability, built with Node.js + Hono + TypeScript + Vue 3.

## 🏗️ Architecture Overview

### Backend (Node.js + Hono)
- **Statistics Signatures**: Typed contracts for external applications
- **Aggregation Service**: Collects, normalizes, and aggregates statistics
- **RESTful API**: Fast, type-safe endpoints for registration, collection, and visualization
- **Prisma ORM**: Type-safe database access with MySQL

### Frontend (Vue 3 + TypeScript)
- **Dynamic Visualization**: Auto-selects charts based on statistic type
- **Full TypeScript**: Completely typed for maintainability
- **Responsive Design**: Mobile-friendly dashboard
- **Vite**: Lightning-fast development and builds

## 📦 Project Structure

```
GBS-Stats-Dashboards/
├── backend-node/           # Node.js + Hono backend
│   ├── src/
│   │   ├── index.ts       # Application entry point
│   │   ├── config/        # Configuration
│   │   ├── db/            # Database & Prisma ORM
│   │   ├── middleware/    # CORS, logging
│   │   ├── routes/        # API routes
│   │   └── types/         # TypeScript types
│   ├── prisma/
│   │   └── schema.prisma  # Database schema
│   ├── package.json
│   └── tsconfig.json
│
├── frontend/               # Vue 3 + TypeScript dashboard
│   ├── src/
│   │   ├── main.ts        # Application entry
│   │   ├── components/    # Reusable UI components
│   │   ├── views/         # Page components
│   │   ├── services/      # API service layer
│   │   └── models/        # TypeScript interfaces
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
│
├── start-backend.sh       # Backend startup script
└── README.md              # This file
```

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
