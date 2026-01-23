/**
 * CORS middleware
 */

import { cors } from 'hono/cors';
import { config } from '../config/index.js';

export const corsMiddleware = cors({
  origin: config.cors.origins,
  allowMethods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'],
  allowHeaders: ['Content-Type', 'Authorization'],
  credentials: true,
});
