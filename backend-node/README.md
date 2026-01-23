# GBS Statistics Dashboard - Node.js Backend

Modern TypeScript backend using Hono framework and Prisma ORM.

## Tech Stack

- **Runtime**: Node.js 18+
- **Framework**: Hono (Fast, lightweight web framework)
- **Language**: TypeScript
- **ORM**: Prisma (MySQL)
- **Validation**: Zod

## Quick Start

### 1. Install Dependencies

```bash
cd backend-node
npm install
```

### 2. Configure Database

Copy environment file:
```bash
cp .env.example .env
```

Edit `.env` with your MySQL credentials:
```env
DATABASE_URL="mysql://root:password@localhost:3306/gbs_stats"
```

### 3. Initialize Database

Generate Prisma client:
```bash
npm run db:generate
```

Push schema to database:
```bash
npm run db:push
```

### 4. Seed Test Data

```bash
npm run db:seed
```

### 5. Start Development Server

```bash
npm run dev
```

Server will start on http://localhost:8000

## API Endpoints

### Health
- `GET /` - API info
- `GET /health` - Health check

### Statistics
- `POST /api/stats/ingest` - Ingest statistics
- `GET /api/stats/raw` - Get raw statistics
- `GET /api/stats/dashboard` - Get dashboard data
- `GET /api/stats/by-app` - Get statistics by application
- `GET /api/stats/metrics` - List all metrics
- `DELETE /api/stats/clear` - Clear all statistics

### Registry
- `POST /api/apps/register` - Register application
- `GET /api/apps` - List applications
- `GET /api/apps/:appName` - Get application
- `DELETE /api/apps/:appName` - Delete application
- `PATCH /api/apps/:appName/toggle` - Toggle status

## Scripts

- `npm run dev` - Start development server with hot reload
- `npm run build` - Build for production
- `npm start` - Start production server
- `npm run db:push` - Push schema changes to database
- `npm run db:studio` - Open Prisma Studio
- `npm run db:generate` - Generate Prisma client
- `npm run db:seed` - Seed database with test data

## Project Structure

```
backend-node/
├── src/
│   ├── config/          # Configuration
│   ├── db/              # Database (Prisma client, repository)
│   ├── middleware/      # Hono middleware
│   ├── routes/          # API routes
│   ├── types/           # TypeScript types
│   └── index.ts         # Application entry
├── prisma/
│   └── schema.prisma    # Database schema
├── package.json
├── tsconfig.json
└── README.md
```

## Features

- ✅ TypeScript with strict mode
- ✅ Prisma ORM with MySQL
- ✅ Hono web framework (fast & lightweight)
- ✅ CORS support
- ✅ Request logging
- ✅ Graceful shutdown
- ✅ Environment configuration
- ✅ Database seeding
- ✅ Hot reload in development

## Migration from Python

This backend replaces the FastAPI Python backend with 100% feature parity:
- All API endpoints maintained
- Same database schema
- Same response formats
- Compatible with existing frontend
- Better performance with Hono
- Type safety with TypeScript
