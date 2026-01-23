/**
 * Application registry API routes
 */

import { Hono } from 'hono';
import { RegisteredAppRepository } from '../db/repository.js';
import type { RegisteredAppRequest, RegisteredAppResponse } from '../types/statistics.js';

const registry = new Hono();

/**
 * POST /register - Register a new application
 */
registry.post('/register', async (c) => {
  try {
    const body = await c.req.json<RegisteredAppRequest>();

    // Check if app already exists
    const existing = await RegisteredAppRepository.getAppByName(body.appName);
    if (existing) {
      return c.json(
        { error: `Application '${body.appName}' is already registered` },
        409
      );
    }

    await RegisteredAppRepository.createApp(body);

    const response: RegisteredAppResponse = {
      success: true,
      message: `Application '${body.appName}' registered successfully`,
      appName: body.appName,
    };

    return c.json(response, 201);
  } catch (error) {
    console.error('Error registering application:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

/**
 * GET / - List all registered applications
 */
registry.get('/', async (c) => {
  try {
    const activeOnly = c.req.query('active_only') === 'true';
    const apps = await RegisteredAppRepository.getAllApps(activeOnly);
    return c.json(apps);
  } catch (error) {
    console.error('Error fetching applications:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

/**
 * GET /:appName - Get specific application
 */
registry.get('/:appName', async (c) => {
  try {
    const appName = c.req.param('appName');
    const app = await RegisteredAppRepository.getAppByName(appName);

    if (!app) {
      return c.json({ error: `Application '${appName}' not found` }, 404);
    }

    return c.json(app);
  } catch (error) {
    console.error('Error fetching application:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

/**
 * DELETE /:appName - Unregister application
 */
registry.delete('/:appName', async (c) => {
  try {
    const appName = c.req.param('appName');
    const deleted = await RegisteredAppRepository.deleteApp(appName);

    if (!deleted) {
      return c.json({ error: `Application '${appName}' not found` }, 404);
    }

    console.log(`Unregistered application: ${appName}`);
    return c.body(null, 204);
  } catch (error) {
    console.error('Error unregistering application:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

/**
 * PATCH /:appName/toggle - Toggle application status
 */
registry.patch('/:appName/toggle', async (c) => {
  try {
    const appName = c.req.param('appName');
    const app = await RegisteredAppRepository.toggleAppStatus(appName);

    if (!app) {
      return c.json({ error: `Application '${appName}' not found` }, 404);
    }

    const status = app.isActive ? 'activated' : 'deactivated';
    console.log(`Application '${appName}' ${status}`);

    return c.json(app);
  } catch (error) {
    console.error('Error toggling application status:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

export default registry;
