/**
 * Statistics API routes
 */

import { Hono } from 'hono';
import { StatisticRepository } from '../db/repository.js';
import type { 
  StatisticsIngestRequest, 
  StatisticsIngestResponse,
  DashboardData,
  StatsByApp 
} from '../types/statistics.js';

const statistics = new Hono();

/**
 * POST /ingest - Ingest statistics
 */
statistics.post('/ingest', async (c) => {
  try {
    const body = await c.req.json<StatisticsIngestRequest>();
    
    if (!body.statistics || !Array.isArray(body.statistics)) {
      return c.json({ error: 'Invalid request body' }, 400);
    }

    const { successful, failed } = await StatisticRepository.createStatistics(body.statistics);

    const response: StatisticsIngestResponse = {
      success: true,
      message: `Ingested ${successful} statistics`,
      ingestedCount: successful,
      failedCount: failed,
    };

    return c.json(response, 201);
  } catch (error) {
    console.error('Error ingesting statistics:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

/**
 * GET /raw - Get raw statistics
 */
statistics.get('/raw', async (c) => {
  try {
    const sourceApp = c.req.query('source_app');
    const metricName = c.req.query('metric_name');
    const limit = parseInt(c.req.query('limit') || '100');
    const offset = parseInt(c.req.query('offset') || '0');

    const stats = await StatisticRepository.getStatistics({
      sourceApp,
      metricName,
      limit,
      offset,
    });

    return c.json(stats);
  } catch (error) {
    console.error('Error fetching raw statistics:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

/**
 * GET /dashboard - Get dashboard data
 */
statistics.get('/dashboard', async (c) => {
  try {
    const endTime = new Date();
    const startTime = new Date(endTime.getTime() - 24 * 60 * 60 * 1000); // Last 24 hours

    const stats = await StatisticRepository.getStatistics({
      startTime,
      endTime,
      limit: 1000,
    });

    if (stats.length === 0) {
      const emptyData: DashboardData = {
        totalStatistics: 0,
        counters: [],
        timeseries: [],
        categorical: [],
        status: [],
        bySource: {},
        byMetric: {},
      };
      return c.json(emptyData);
    }

    // Aggregate data
    const bySource: Record<string, number> = {};
    const byMetric: Record<string, number> = {};

    stats.forEach((stat: any) => {
      bySource[stat.sourceApp] = (bySource[stat.sourceApp] || 0) + 1;
      byMetric[stat.metricName] = (byMetric[stat.metricName] || 0) + 1;
    });

    const dashboardData: DashboardData = {
      totalStatistics: stats.length,
      counters: [],
      timeseries: [],
      categorical: [],
      status: [],
      bySource,
      byMetric,
    };

    return c.json(dashboardData);
  } catch (error) {
    console.error('Error fetching dashboard data:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

/**
 * GET /by-app - Get statistics by application
 */
statistics.get('/by-app', async (c) => {
  try {
    const endTime = new Date();
    const startTime = new Date(endTime.getTime() - 24 * 60 * 60 * 1000);

    const stats = await StatisticRepository.getStatistics({
      startTime,
      endTime,
      limit: 10000,
    });

    if (stats.length === 0) {
      return c.json({ apps: {}, totalApps: 0, appNames: [] });
    }

    const appsData: StatsByApp['apps'] = {};

    stats.forEach((stat: any) => {
      const appName = stat.sourceApp;

      if (!appsData[appName]) {
        appsData[appName] = {
          appName,
          totalMetrics: 0,
          kpis: [],
          timeseries: [],
          categorical: [],
          status: [],
          metrics: [],
          uniqueMetrics: 0,
        };
      }

      appsData[appName].totalMetrics++;

      // Categorize by type
      if (stat.status) {
        appsData[appName].status.push({
          metricName: stat.metricName,
          status: stat.status,
          statusLevel: stat.statusLevel,
          message: stat.message || '',
          timestamp: stat.timestamp,
        });
      } else if (stat.jsonValue) {
        appsData[appName].categorical.push({
          metricName: stat.metricName,
          categories: stat.jsonValue,
          unit: stat.unit,
          timestamp: stat.timestamp,
        });
      } else if (stat.interval) {
        appsData[appName].timeseries.push({
          metricName: stat.metricName,
          value: stat.numericValue,
          unit: stat.unit,
          timestamp: stat.timestamp,
          interval: stat.interval,
        });
      } else if (stat.numericValue !== null) {
        appsData[appName].kpis.push({
          metricName: stat.metricName,
          value: stat.numericValue,
          unit: stat.unit,
          timestamp: stat.timestamp,
        });
      }
    });

    // Calculate unique metrics
    Object.keys(appsData).forEach(appName => {
      const metrics = new Set<string>();
      stats
        .filter((s: any) => s.sourceApp === appName)
        .forEach((s: any) => metrics.add(s.metricName));
      
      appsData[appName].metrics = Array.from(metrics).sort();
      appsData[appName].uniqueMetrics = metrics.size;
    });

    const response: StatsByApp = {
      apps: appsData,
      totalApps: Object.keys(appsData).length,
      appNames: Object.keys(appsData).sort(),
    };

    return c.json(response);
  } catch (error) {
    console.error('Error fetching stats by app:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

/**
 * GET /metrics - List all metrics
 */
statistics.get('/metrics', async (c) => {
  try {
    const sources = await StatisticRepository.getAllSourceApps();
    
    const metricsBySource: Record<string, string[]> = {};
    const allMetrics = new Set<string>();

    for (const source of sources) {
      const metrics = await StatisticRepository.getMetricsByApp(source);
      metricsBySource[source] = metrics;
      metrics.forEach((m: string) => allMetrics.add(m));
    }

    return c.json({
      metrics: Array.from(allMetrics).sort(),
      sources: sources.sort(),
      metrics_by_source: metricsBySource,
      total_metrics: allMetrics.size,
      total_sources: sources.length,
    });
  } catch (error) {
    console.error('Error fetching metrics:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

/**
 * DELETE /clear - Clear all statistics
 */
statistics.delete('/clear', async (c) => {
  try {
    const count = await StatisticRepository.clearAll();
    console.log(`Cleared ${count} statistics`);
    return c.body(null, 204);
  } catch (error) {
    console.error('Error clearing statistics:', error);
    return c.json({ error: 'Internal server error' }, 500);
  }
});

export default statistics;
