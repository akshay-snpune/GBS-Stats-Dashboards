/**
 * Application configuration
 */

export const config = {
  app: {
    name: process.env.APP_NAME || 'GBS Statistics Aggregation Platform',
    version: process.env.APP_VERSION || '1.0.0',
    debug: process.env.DEBUG === 'true',
  },
  
  server: {
    port: parseInt(process.env.PORT || '8000'),
    host: process.env.HOST || '0.0.0.0',
  },
  
  database: {
    url: process.env.DATABASE_URL || 'mysql://root:password@localhost:3306/gbs_stats',
  },
  
  cors: {
    origins: (process.env.CORS_ORIGINS || 'http://localhost:5173,http://localhost:3000').split(','),
  },
  
  statistics: {
    maxPerRequest: parseInt(process.env.MAX_STATISTICS_PER_REQUEST || '1000'),
    defaultAggregationWindowMinutes: parseInt(process.env.DEFAULT_AGGREGATION_WINDOW_MINUTES || '60'),
  },
  
  externalApps: {
    timeoutSeconds: parseInt(process.env.EXTERNAL_APP_TIMEOUT_SECONDS || '30'),
  },
} as const;
