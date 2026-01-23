/**
 * Logger middleware
 */

import { logger } from 'hono/logger';

export const loggerMiddleware = logger((message) => {
  const timestamp = new Date().toISOString();
  console.log(`${timestamp} - ${message}`);
});
