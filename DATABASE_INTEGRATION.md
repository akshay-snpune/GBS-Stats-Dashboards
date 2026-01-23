# Database Integration Summary

## Overview

The GBS Statistics Dashboard now uses **SQLAlchemy ORM** with support for both **SQLite** (development) and **MySQL** (production) databases.

## What Changed

### Before (In-Memory Storage)
- Statistics stored in Python list: `statistics_store = []`
- Registered apps stored in dictionary: `registered_apps = {}`
- Data lost on application restart
- No persistence, queries, or analytics

### After (Database Storage)
- **Persistent storage** in SQLite/MySQL
- **Structured schema** with indexes for performance
- **Full CRUD operations** via repository pattern
- **Query capabilities** (filtering, pagination, aggregation)
- **Data retention** across restarts

## Database Architecture

### Tables

#### 1. `statistics` Table
Stores all types of statistics with flexible schema:

| Field | Type | Purpose |
|-------|------|---------|
| id | INTEGER (PK) | Unique identifier |
| source_app | VARCHAR(100) | Application name |
| metric_name | VARCHAR(200) | Metric identifier |
| timestamp | DATETIME | When recorded |
| numeric_value | FLOAT | Counter/timeseries values |
| string_value | VARCHAR(500) | Status text |
| json_value | JSON | Categorical data |
| interval | VARCHAR(20) | Timeseries interval |
| status | VARCHAR(50) | Status value |
| status_level | VARCHAR(20) | success/warning/error |
| message | TEXT | Status message |
| unit | VARCHAR(50) | Unit of measurement |
| aggregation_type | VARCHAR(20) | How to aggregate |
| visualization_hint | VARCHAR(50) | UI suggestion |
| tags | JSON | Optional metadata |
| stat_metadata | JSON | Additional context |
| created_at | DATETIME | Record creation |

**Indexes:** source_app, metric_name, timestamp

#### 2. `registered_apps` Table
Stores registered external applications:

| Field | Type | Purpose |
|-------|------|---------|
| id | INTEGER (PK) | Unique identifier |
| app_name | VARCHAR(100) UNIQUE | App identifier |
| app_url | VARCHAR(500) | Base URL |
| statistics_endpoint | VARCHAR(200) | Stats path |
| description | TEXT | App description |
| is_active | BOOLEAN | Polling status |
| collection_interval_minutes | INTEGER | Poll frequency |
| registered_at | DATETIME | Registration time |
| last_collected | DATETIME | Last poll time |
| updated_at | DATETIME | Last update |

## Code Structure

```
backend/
├── app/
│   ├── db/
│   │   ├── __init__.py          # Database configuration & session management
│   │   ├── models.py            # SQLAlchemy models (StatisticDB, RegisteredAppDB)
│   │   └── repository.py        # Data access layer (CRUD operations)
│   └── api/routes/
│       ├── statistics.py        # Updated to use database
│       └── registry.py          # Updated to use database
├── init_db.py                   # Database initialization script
├── gbs_stats.db                 # SQLite database file
└── .env.example                 # Configuration template
```

### Key Components

1. **Database Session Management** (`app/db/__init__.py`)
   - `get_db()`: Dependency injection for FastAPI routes
   - `get_db_context()`: Context manager for scripts
   - `init_db()`: Create all tables
   - `drop_db()`: Drop all tables

2. **Repository Pattern** (`app/db/repository.py`)
   - `StatisticRepository`: CRUD for statistics
   - `RegisteredAppRepository`: CRUD for registered apps
   - Clean separation between business logic and data access

3. **Database Models** (`app/db/models.py`)
   - `StatisticDB`: SQLAlchemy model for statistics table
   - `RegisteredAppDB`: SQLAlchemy model for registered_apps table

## Usage

### Initialize Database

```bash
cd backend

# Create tables
python init_db.py

# Drop existing and recreate with test data
python init_db.py --drop --load-test-data
```

### Switch Between SQLite and MySQL

**SQLite (Development):**
```python
# config.py
database_url: str = "sqlite:///./gbs_stats.db"
```

**MySQL (Production):**
```python
# config.py or .env
database_url: str = "mysql+pymysql://user:password@localhost:3306/gbs_stats"
```

### Query Examples

```python
from app.db import get_db_context
from app.db.repository import StatisticRepository

with get_db_context() as db:
    # Get recent statistics
    stats = StatisticRepository.get_statistics(
        db, 
        source_app="user-service",
        limit=100
    )
    
    # Get all apps
    apps = StatisticRepository.get_all_source_apps(db)
    
    # Delete old data
    deleted = StatisticRepository.delete_old_statistics(
        db, 
        before_date=datetime.now() - timedelta(days=30)
    )
```

## API Changes

All API endpoints remain **backward compatible**. No changes required in frontend or external integrations.

### Updated Endpoints

All endpoints now use database via dependency injection:

```python
@router.post("/ingest")
async def ingest_statistics(
    request: StatisticsIngestRequest,
    db: Session = Depends(get_db),  # Database session injected
) -> StatisticsIngestResponse:
    # Save to database instead of in-memory list
    StatisticRepository.create_statistic(db, stat)
    ...
```

## Database Files

- **SQLite**: `backend/gbs_stats.db` (60KB with test data)
- **MySQL**: Tables created in `gbs_stats` database

## Benefits

1. **Persistence**: Data survives application restarts
2. **Scalability**: Handle millions of statistics
3. **Query Power**: Complex filtering and aggregation
4. **Analytics**: Historical data analysis
5. **Backup**: Easy database dumps
6. **Production Ready**: MySQL support for high-volume deployments

## Migration Path

### From In-Memory to Database

1. **Install dependencies**: ✅ Already done (SQLAlchemy, PyMySQL)
2. **Update config**: ✅ Database URL configured
3. **Initialize database**: ✅ Run `python init_db.py`
4. **Update routes**: ✅ All routes updated to use database
5. **Test**: Load test data and verify endpoints

### No Downtime Migration (Production)

1. Deploy new code with database support
2. Run `init_db.py` to create tables
3. Restart application
4. Statistics start flowing to database immediately

## Performance

### Indexes

Optimized indexes for common query patterns:
- `(source_app, metric_name)` - App-specific metrics
- `(timestamp, source_app)` - Time-range queries
- `created_at` - Record management

### Connection Pooling

- Pool size: 5 connections
- Max overflow: 10 connections
- Pre-ping enabled for connection health

### Query Limits

- Default limit: 1000 records per query
- Configurable via `MAX_STATISTICS_PER_REQUEST`
- Pagination support with offset

## Maintenance

### Backup (SQLite)

```bash
cp backend/gbs_stats.db backend/gbs_stats_backup_$(date +%Y%m%d).db
```

### Backup (MySQL)

```bash
mysqldump -u root -p gbs_stats > backup.sql
```

### Clean Old Data

```bash
# Via Python
from app.db import get_db_context
from app.db.repository import StatisticRepository
from datetime import datetime, timedelta

with get_db_context() as db:
    count = StatisticRepository.delete_old_statistics(
        db, 
        datetime.now() - timedelta(days=30)
    )
    print(f"Deleted {count} old statistics")
```

### View Database

**SQLite:**
```bash
sqlite3 backend/gbs_stats.db
.tables
SELECT COUNT(*) FROM statistics;
SELECT * FROM statistics LIMIT 10;
```

**MySQL:**
```bash
mysql -u root -p gbs_stats
SHOW TABLES;
SELECT COUNT(*) FROM statistics;
```

## Testing

Database is automatically initialized on application startup. Test with:

```bash
# Start backend
cd backend
uvicorn app.main:app --reload

# Test endpoints
curl http://localhost:8000/api/stats/metrics
curl http://localhost:8000/api/stats/by-app
```

## Troubleshooting

### Database Not Found
```bash
python backend/init_db.py
```

### Connection Errors
Check `DATABASE_URL` in `.env` or `config.py`

### Performance Issues
- Add indexes for custom queries
- Increase connection pool size
- Consider MySQL for production

## See Also

- **[DATABASE.md](DATABASE.md)** - Detailed database setup guide
- **[QUICKSTART.md](QUICKSTART.md)** - Getting started
- **[API.md](API.md)** - API documentation
