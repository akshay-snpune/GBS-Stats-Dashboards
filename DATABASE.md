# MySQL Database Integration

This application uses MySQL with Prisma ORM to persist statistics and registered applications.

## Quick Setup

### 1. Install MySQL

**macOS (Homebrew):**
```bash
brew install mysql
brew services start mysql
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install mysql-server
sudo systemctl start mysql
```

**Windows:**
Download from https://dev.mysql.com/downloads/mysql/

### 2. Create Database

```bash
mysql -u root -p
```

```sql
CREATE DATABASE gbs_stats CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'gbs_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON gbs_stats.* TO 'gbs_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 3. Configure Environment

Copy the example environment file:
```bash
cd backend-node
cp .env.example .env
```

Edit `.env` and update the database URL:
```
DATABASE_URL="mysql://root:your_password@localhost:3306/gbs_stats"
```

### 4. Install Node.js Dependencies

```bash
cd backend-node
npm install
```

### 5. Initialize Database

Generate Prisma Client and push schema:
```bash
npm run db:generate
npm run db:push
```

To seed with test data:
```bash
npm run db:seed
```

### 6. Start Application

```bash
npm start
# Or for development with watch mode:
npm run dev
```

Or use the startup script from root:
```bash
./start-backend.sh
```

## Database Schema

### statistics Table

Stores all types of statistics with flexible schema.

| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-incrementing primary key |
| source_app | VARCHAR(100) | Source application name |
| metric_name | VARCHAR(200) | Metric identifier |
| timestamp | DATETIME | When metric was recorded |
| unit | VARCHAR(50) | Unit of measurement |
| aggregation_type | VARCHAR(20) | sum, avg, count, min, max, last, first |
| visualization_hint | VARCHAR(50) | UI display suggestion |
| numeric_value | FLOAT | For counter/timeseries metrics |
| string_value | VARCHAR(500) | For status text |
| json_value | JSON | For categorical data |
| interval | VARCHAR(20) | For timeseries (hour, day, etc.) |
| status | VARCHAR(50) | For status metrics |
| status_level | VARCHAR(20) | success, warning, error, info |
| message | TEXT | Status message |
| tags | JSON | Optional metadata tags |
| stat_metadata | JSON | Additional context |
| created_at | DATETIME | Record creation timestamp |

**Indexes:**
- `idx_source_metric` on (source_app, metric_name)
- `idx_timestamp_app` on (timestamp, source_app)
- `idx_created_at` on (created_at)

### registered_apps Table

Stores registered external applications.

| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-incrementing primary key |
| app_name | VARCHAR(100) UNIQUE | Application name |
| app_url | VARCHAR(500) | Base URL |
| statistics_endpoint | VARCHAR(200) | Stats endpoint path |
| description | TEXT | Application description |
| is_active | BOOLEAN | Active polling status |
| collection_interval_minutes | INT | Collection frequency |
| registered_at | DATETIME | Registration timestamp |
| last_collected | DATETIME | Last collection time |
| updated_at | DATETIME | Last update timestamp |

## Database Operations

### View Statistics

```sql
-- Recent statistics
SELECT * FROM statistics 
ORDER BY timestamp DESC 
LIMIT 20;

-- Statistics by application
SELECT source_app, COUNT(*) as count, MAX(timestamp) as latest
FROM statistics
GROUP BY source_app;

-- Today's statistics
SELECT * FROM statistics
WHERE timestamp >= CURDATE()
ORDER BY timestamp DESC;
```

### View Registered Apps

```sql
-- All registered apps
SELECT * FROM registered_apps;

-- Active apps
SELECT * FROM registered_apps 
WHERE is_active = true;

-- Apps with recent collections
SELECT app_name, last_collected,
       TIMESTAMPDIFF(MINUTE, last_collected, NOW()) as minutes_ago
FROM registered_apps
WHERE last_collected IS NOT NULL
ORDER BY last_collected DESC;
```

### Maintenance

```sql
-- Delete old statistics (older than 30 days)
DELETE FROM statistics 
WHERE timestamp < DATE_SUB(NOW(), INTERVAL 30 DAY);

-- Reset all statistics
TRUNCATE TABLE statistics;

-- Reset registered apps
TRUNCATE TABLE registered_apps;
```

## Backup and Restore

### Backup Database

```bash
mysqldump -u gbs_user -p gbs_stats > backup_$(date +%Y%m%d).sql
```

### Restore Database

```bash
mysql -u gbs_user -p gbs_stats < backup_20260123.sql
```

## Connection Pooling

The application uses SQLAlchemy connection pooling:

- **Pool Size**: 5 connections (configurable via `DATABASE_POOL_SIZE`)
- **Max Overflow**: 10 additional connections (configurable via `DATABASE_MAX_OVERFLOW`)
- **Pre-ping**: Enabled to verify connections before use

## Performance Tips

1. **Indexes**: The schema includes optimized indexes for common queries
2. **Partitioning**: For high-volume deployments, consider partitioning the statistics table by timestamp
3. **Archiving**: Set up a cron job to archive old statistics
4. **Monitoring**: Use MySQL slow query log to identify optimization opportunities

```sql
-- Enable slow query log
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 1;  -- Log queries taking > 1 second
```

## Troubleshooting

### Connection Errors

```
sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError) (2003, "Can't connect to MySQL server")
```

**Solution**: Verify MySQL is running:
```bash
# macOS
brew services list | grep mysql

# Linux
sudo systemctl status mysql
```

### Authentication Failed

```
sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError) (1045, "Access denied for user")
```

**Solution**: Check credentials in `.env` file and MySQL user permissions.

### Database Not Found

```
sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError) (1049, "Unknown database 'gbs_stats'")
```

**Solution**: Create the database:
```sql
CREATE DATABASE gbs_stats;
```

### Table Doesn't Exist

```
sqlalchemy.exc.ProgrammingError: (pymysql.err.ProgrammingError) (1146, "Table 'gbs_stats.statistics' doesn't exist")
```

**Solution**: Run database initialization:
```bash
python init_db.py
```

## Migration (Alembic)

For production deployments, use Alembic for schema migrations:

```bash
# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial schema"

# Apply migration
alembic upgrade head
```

## See Also

- [QUICKSTART.md](../QUICKSTART.md) - Getting started guide
- [API.md](../API.md) - API documentation
- [TEST_DATA.md](../TEST_DATA.md) - Test data examples
