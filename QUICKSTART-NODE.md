# Node.js + Hono Quick Reference

## 🚀 Quick Start

### Start Everything
```bash
# Terminal 1: Backend
./start-backend.sh

# Terminal 2: Frontend
cd frontend && npm run dev
```

### Access Points
- **Frontend**: http://localhost:5173
- **Backend**: http://localhost:8000
- **Health**: http://localhost:8000/health
- **API Base**: http://localhost:8000/api

## 📁 Key Files

### Backend Configuration
- `backend-node/src/index.ts` - Application entry point
- `backend-node/src/config/index.ts` - Environment config
- `backend-node/prisma/schema.prisma` - Database schema
- `backend-node/.env` - Environment variables
- `backend-node/package.json` - Dependencies & scripts

### API Routes
- `backend-node/src/routes/statistics.ts` - Statistics API
- `backend-node/src/routes/registry.ts` - App registry API

### Database
- `backend-node/src/db/client.ts` - Prisma client
- `backend-node/src/db/repository.ts` - Data access layer
- `backend-node/src/db/seed.ts` - Database seeding

## 🔧 Common Commands

### Backend Development
```bash
cd backend-node

# Development (watch mode)
npm run dev

# Build production
npm run build

# Start production
npm start

# Database operations
npm run db:push       # Sync schema to DB
npm run db:generate   # Generate Prisma client
npm run db:studio     # Open database GUI
npm run db:seed       # Load test data
```

### Frontend Development
```bash
cd frontend

# Start dev server
npm run dev

# Build production
npm run build

# Type check
npm run type-check
```

### Database Commands
```bash
# Connect to MySQL
mysql -uroot -pinfogird.46

# Use database
use gbs_stats;

# Check statistics count
SELECT COUNT(*) FROM statistics;

# Check registered apps
SELECT * FROM registered_apps;

# Clear all statistics
TRUNCATE TABLE statistics;
```

## 🧪 Testing API

### Health Check
```bash
curl http://localhost:8000/health
```

### Get Dashboard Data
```bash
curl http://localhost:8000/api/stats/dashboard | python3 -m json.tool
```

### Get App Statistics
```bash
curl "http://localhost:8000/api/stats/by-app?app=user-service" | python3 -m json.tool
```

### Get Raw Statistics
```bash
curl "http://localhost:8000/api/stats/raw?limit=10" | python3 -m json.tool
```

### Get All Metrics
```bash
curl http://localhost:8000/api/stats/metrics | python3 -m json.tool
```

### Ingest Statistics
```bash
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

### Register Application
```bash
curl -X POST http://localhost:8000/api/apps/register \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "my-app",
    "appUrl": "http://my-app:3000",
    "statisticsEndpoint": "/metrics",
    "description": "My application",
    "collectionIntervalMinutes": 5
  }'
```

### List Applications
```bash
curl http://localhost:8000/api/apps | python3 -m json.tool
```

## 🐛 Troubleshooting

### Backend Won't Start
```bash
# Check if port 8000 is in use
lsof -ti:8000

# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Check MySQL is running
mysql -uroot -pinfogird.46 -e "SELECT 1"

# Regenerate Prisma client
cd backend-node && npm run db:generate
```

### Database Connection Issues
```bash
# Verify DATABASE_URL in .env
cd backend-node && cat .env | grep DATABASE_URL

# Test MySQL connection
mysql -uroot -pinfogird.46 -e "SHOW DATABASES"

# Sync schema to database
cd backend-node && npm run db:push
```

### TypeScript Build Errors
```bash
# Clean and rebuild
cd backend-node
rm -rf dist node_modules
npm install
npm run build
```

### Frontend Can't Connect
```bash
# Check backend is running
curl http://localhost:8000/health

# Check CORS configuration
# Edit backend-node/.env and verify CORS_ORIGINS includes frontend URL
```

## 📊 Environment Variables

### Backend (.env)
```env
# Required
DATABASE_URL="mysql://root:password@localhost:3306/gbs_stats"

# Server
PORT=8000
HOST=0.0.0.0

# CORS
CORS_ORIGINS="http://localhost:5173,http://localhost:3000"

# Optional
APP_NAME="GBS Statistics Aggregation Platform"
APP_VERSION="1.0.0"
DEBUG=true
MAX_STATISTICS_PER_REQUEST=1000
DEFAULT_AGGREGATION_WINDOW_MINUTES=60
EXTERNAL_APP_TIMEOUT_SECONDS=30
```

### Frontend (.env - optional)
```env
VITE_API_URL=http://localhost:8000/api
```

## 📦 Dependencies

### Backend (Production)
- `hono` - Web framework
- `@hono/node-server` - Node.js adapter
- `@prisma/client` - Database ORM
- `zod` - Schema validation

### Backend (Development)
- `typescript` - TypeScript compiler
- `tsx` - TypeScript executor
- `prisma` - Prisma CLI
- `@types/node` - Node.js types

### Frontend
- `vue` - Vue 3 framework
- `typescript` - TypeScript support
- `vite` - Build tool
- `axios` - HTTP client

## 🔑 Key Concepts

### Prisma ORM
```typescript
// Auto-generated types
import { prisma } from './db/client'

// Type-safe queries
const stats = await prisma.statistic.findMany({
  where: { sourceApp: 'user-service' },
  orderBy: { timestamp: 'desc' },
  take: 10
})
```

### Hono Routing
```typescript
import { Hono } from 'hono'

const app = new Hono()

// Define routes
app.get('/api/stats', async (c) => {
  const data = await getStats()
  return c.json(data)
})
```

### Repository Pattern
```typescript
// Encapsulate database logic
export class StatisticRepository {
  static async create(data: any) {
    return await prisma.statistic.create({ data })
  }
  
  static async findMany(filters: any) {
    return await prisma.statistic.findMany(filters)
  }
}
```

## 📈 Performance Tips

1. **Use Connection Pooling**: Already configured in Prisma
2. **Add Indexes**: Defined in schema for common queries
3. **Limit Result Sets**: Use `take` and `skip` for pagination
4. **Cache Frequently Accessed Data**: Consider Redis for hot data
5. **Use Select to Limit Fields**: Only fetch needed columns

## 🎯 Common Tasks

### Add New API Endpoint
1. Edit `backend-node/src/routes/statistics.ts` or `registry.ts`
2. Add route handler
3. No restart needed (auto-reload with tsx watch)

### Change Database Schema
1. Edit `backend-node/prisma/schema.prisma`
2. Run `npm run db:push`
3. Run `npm run db:generate`
4. Restart backend

### Add New Statistic Type
1. Define in `backend-node/src/types/statistics.ts`
2. Update repository methods if needed
3. TypeScript will enforce types everywhere

### Update Frontend
1. Edit Vue components in `frontend/src/`
2. Changes auto-reload with HMR
3. Types should match backend types

## 📝 Logs

### Backend Logs
```bash
# Logs show on stdout when running
npm start

# Sample log output:
# Starting GBS Statistics Aggregation Platform v1.0.0
# ✓ Database connected successfully
# ✓ Server running on http://0.0.0.0:8000
# 2026-01-23T09:35:40.329Z - <-- GET /health
# 2026-01-23T09:35:40.330Z - --> GET /health 200 1ms
```

### Prisma Query Logs
Set in .env:
```env
DEBUG=true
```

Logs show all SQL queries:
```
prisma:query SELECT * FROM statistics WHERE source_app = ?
```

## 🎓 Learning Resources

- **Hono**: https://hono.dev
- **Prisma**: https://www.prisma.io/docs
- **TypeScript**: https://www.typescriptlang.org/docs
- **Vue 3**: https://vuejs.org/guide
- **Vite**: https://vitejs.dev

## 💡 Tips

1. **Always use TypeScript types** - Catch errors early
2. **Use Prisma Studio** - Visual database browser (`npm run db:studio`)
3. **Check health endpoint** - First thing when debugging
4. **Use tsx watch for dev** - Auto-reload on changes
5. **Read error messages carefully** - TypeScript provides helpful hints
6. **Use Git** - Commit often, especially before schema changes
7. **Test API with curl** - Faster than browser testing
8. **Keep .env secure** - Never commit to git

## 🚨 Emergency Procedures

### Complete Reset
```bash
# 1. Stop all processes
lsof -ti:8000 | xargs kill -9
lsof -ti:5173 | xargs kill -9

# 2. Reset database
mysql -uroot -pinfogird.46 -e "DROP DATABASE IF EXISTS gbs_stats; CREATE DATABASE gbs_stats;"

# 3. Rebuild backend
cd backend-node
rm -rf dist node_modules
npm install
npm run db:push
npm run db:generate
npm run db:seed
npm run build

# 4. Start backend
npm start

# 5. Start frontend
cd ../frontend
npm run dev
```

### Backup Database
```bash
mysqldump -uroot -pinfogird.46 gbs_stats > backup_$(date +%Y%m%d_%H%M%S).sql
```

### Restore Database
```bash
mysql -uroot -pinfogird.46 gbs_stats < backup_20260123_143000.sql
```

## ✅ Health Check List

Before deploying or after major changes:

- [ ] Backend starts without errors
- [ ] Database connection works
- [ ] Health endpoint responds
- [ ] Dashboard endpoint returns data
- [ ] Frontend loads without console errors
- [ ] API calls succeed
- [ ] CORS allows frontend domain
- [ ] TypeScript compiles cleanly
- [ ] No Prisma warnings
- [ ] Environment variables loaded
