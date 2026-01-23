/**
 * GBS Statistics Aggregation Platform - Node.js Backend
 * Using Hono Framework with TypeScript
 */

import { serve } from '@hono/node-server';
import { Hono } from 'hono';
import { config } from './config/index.js';
import { corsMiddleware } from './middleware/cors.js';
import { loggerMiddleware } from './middleware/logger.js';
import statistics from './routes/statistics.js';
import registry from './routes/registry.js';
import { prisma } from './db/client.js';

const app = new Hono();

// Middleware
app.use('*', loggerMiddleware);
app.use('*', corsMiddleware);

// Health check
app.get('/', (c) => {
  return c.json({
    name: config.app.name,
    version: config.app.version,
    status: 'operational',
    docs: '/docs',
  });
});

app.get('/health', (c) => {
  return c.json({ status: 'healthy' });
});

// API routes
app.route('/api/stats', statistics);
app.route('/api/apps', registry);

// Database connection test
async function testDatabaseConnection() {
  try {
    await prisma.$connect();
    console.log('✓ Database connected successfully');
  } catch (error) {
    console.error('✗ Database connection failed:', error);
    process.exit(1);
  }
}

// Start server
async function startServer() {
  console.log(`Starting ${config.app.name} v${config.app.version}`);
  
  await testDatabaseConnection();
  
  const server = serve({
    fetch: app.fetch,
    port: config.server.port,
    hostname: config.server.host,
  });

  console.log(`✓ Server running on http://${config.server.host}:${config.server.port}`);
  console.log(`✓ API Base: http://${config.server.host}:${config.server.port}/api`);
  console.log(`✓ Health: http://${config.server.host}:${config.server.port}/health`);
  
  return server;
}

// Graceful shutdown
process.on('SIGINT', async () => {
  console.log('\nShutting down gracefully...');
  await prisma.$disconnect();
  process.exit(0);
});

process.on('SIGTERM', async () => {
  console.log('\nShutting down gracefully...');
  await prisma.$disconnect();
  process.exit(0);
});

// Start the application
startServer().catch((error) => {
  console.error('Failed to start server:', error);
  process.exit(1);
});

export default app;
