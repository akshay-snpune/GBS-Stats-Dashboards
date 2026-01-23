/**
 * Database repository for CRUD operations
 */

import { prisma } from './client.js';
import type { Statistic, RegisteredAppRequest } from '../types/statistics.js';
import { Prisma } from '@prisma/client';

export class StatisticRepository {
  /**
   * Create a single statistic
   */
  static async createStatistic(stat: any) {
    // Support both camelCase and snake_case field names
    const sourceApp = stat.sourceApp || stat.source_app;
    const metricName = stat.metricName || stat.metric_name;
    const aggregationType = stat.aggregationType || stat.aggregation_type;
    const visualizationHint = stat.visualizationHint || stat.visualization_hint;
    const statusLevel = stat.statusLevel || stat.status_level;

    if (!sourceApp || !metricName || !aggregationType || !visualizationHint) {
      throw new Error('Missing required fields: sourceApp, metricName, aggregationType, visualizationHint');
    }

    const data: any = {
      sourceApp,
      metricName,
      timestamp: new Date(stat.timestamp),
      unit: stat.unit,
      aggregationType,
      visualizationHint,
      tags: stat.tags || null,
      statMetadata: stat.metadata || stat.stat_metadata || null,
    };

    // Handle different statistic types
    if ('status' in stat && stat.status) {
      data.status = stat.status;
      data.statusLevel = statusLevel;
      data.message = stat.message;
      data.stringValue = stat.status;
    } else if ('categories' in stat && stat.categories) {
      data.jsonValue = stat.categories as any;
    } else if ('interval' in stat && stat.interval) {
      data.numericValue = typeof stat.value === 'number' ? stat.value : null;
      data.interval = stat.interval;
    } else if (typeof stat.value === 'number') {
      data.numericValue = stat.value;
    } else if (typeof stat.value === 'string') {
      data.stringValue = stat.value;
    } else if (typeof stat.value === 'object') {
      data.jsonValue = stat.value as any;
    }

    return prisma.statistic.create({ data });
  }

  /**
   * Create multiple statistics in batch
   */
  static async createStatistics(stats: any[]) {
    const results = await Promise.allSettled(
      stats.map(stat => this.createStatistic(stat))
    );

    const successful = results.filter(r => r.status === 'fulfilled').length;
    const failed = results.filter(r => r.status === 'rejected').length;

    // Log failed statistics for debugging
    results.forEach((result, index) => {
      if (result.status === 'rejected') {
        console.error(`Failed to create statistic ${index}:`, result.reason);
      }
    });

    return { successful, failed };
  }

  /**
   * Get statistics with filters
   */
  static async getStatistics(params: {
    sourceApp?: string;
    metricName?: string;
    startTime?: Date;
    endTime?: Date;
    limit?: number;
    offset?: number;
  }) {
    const where: any = {};

    if (params.sourceApp) where.sourceApp = params.sourceApp;
    if (params.metricName) where.metricName = params.metricName;
    if (params.startTime || params.endTime) {
      where.timestamp = {};
      if (params.startTime) where.timestamp.gte = params.startTime;
      if (params.endTime) where.timestamp.lte = params.endTime;
    }

    return prisma.statistic.findMany({
      where,
      orderBy: { timestamp: 'desc' },
      take: params.limit || 1000,
      skip: params.offset || 0,
    });
  }

  /**
   * Get all unique source apps
   */
  static async getAllSourceApps() {
    const result = await prisma.statistic.findMany({
      select: { sourceApp: true },
      distinct: ['sourceApp'],
    });
    return result.map((r: { sourceApp: string }) => r.sourceApp);
  }

  /**
   * Get metrics by app
   */
  static async getMetricsByApp(sourceApp: string) {
    const result = await prisma.statistic.findMany({
      where: { sourceApp },
      select: { metricName: true },
      distinct: ['metricName'],
    });
    return result.map((r: { metricName: string }) => r.metricName);
  }

  /**
   * Delete old statistics
   */
  static async deleteOldStatistics(beforeDate: Date) {
    const result = await prisma.statistic.deleteMany({
      where: {
        timestamp: {
          lt: beforeDate,
        },
      },
    });
    return result.count;
  }

  /**
   * Clear all statistics
   */
  static async clearAll() {
    const result = await prisma.statistic.deleteMany({});
    return result.count;
  }
}

export class RegisteredAppRepository {
  /**
   * Create a registered app
   */
  static async createApp(app: RegisteredAppRequest) {
    return prisma.registeredApp.create({
      data: {
        appName: app.appName,
        appUrl: app.appUrl,
        statisticsEndpoint: app.statisticsEndpoint,
        description: app.description,
        collectionIntervalMinutes: app.collectionIntervalMinutes || 5,
      },
    });
  }

  /**
   * Get app by name
   */
  static async getAppByName(appName: string) {
    return prisma.registeredApp.findUnique({
      where: { appName },
    });
  }

  /**
   * Get all apps
   */
  static async getAllApps(activeOnly = false) {
    return prisma.registeredApp.findMany({
      where: activeOnly ? { isActive: true } : undefined,
      orderBy: { appName: 'asc' },
    });
  }

  /**
   * Update app
   */
  static async updateApp(appName: string, data: Partial<RegisteredAppRequest>) {
    return prisma.registeredApp.update({
      where: { appName },
      data,
    });
  }

  /**
   * Update last collected timestamp
   */
  static async updateLastCollected(appName: string, timestamp: Date) {
    return prisma.registeredApp.update({
      where: { appName },
      data: { lastCollected: timestamp },
    });
  }

  /**
   * Toggle app status
   */
  static async toggleAppStatus(appName: string) {
    const app = await this.getAppByName(appName);
    if (!app) return null;

    return prisma.registeredApp.update({
      where: { appName },
      data: { isActive: !app.isActive },
    });
  }

  /**
   * Delete app
   */
  static async deleteApp(appName: string) {
    const result = await prisma.registeredApp.delete({
      where: { appName },
    });
    return !!result;
  }
}
