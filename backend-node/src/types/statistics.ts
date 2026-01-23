/**
 * Type definitions for statistics
 */

export type AggregationType = 'sum' | 'avg' | 'count' | 'min' | 'max' | 'last' | 'first';

export type VisualizationHint = 
  | 'line_chart' 
  | 'bar_chart' 
  | 'pie_chart' 
  | 'kpi_card' 
  | 'table' 
  | 'status_badge' 
  | 'gauge';

export type StatusLevel = 'success' | 'warning' | 'error' | 'info';

export interface BaseStatistic {
  sourceApp: string;
  metricName: string;
  timestamp: string | Date;
  value?: any;
  unit: string;
  aggregationType: AggregationType;
  visualizationHint: VisualizationHint;
  tags?: Record<string, any>;
  metadata?: Record<string, any>;
}

export interface CounterStatistic extends BaseStatistic {
  value: number;
}

export interface TimeSeriesStatistic extends BaseStatistic {
  value: number;
  interval: 'second' | 'minute' | 'hour' | 'day' | 'week' | 'month';
}

export interface CategoricalStatistic extends Omit<BaseStatistic, 'value'> {
  categories: Record<string, number>;
}

export interface StatusStatistic extends Omit<BaseStatistic, 'value'> {
  status: string;
  statusLevel: StatusLevel;
  message?: string;
}

export type Statistic = BaseStatistic | CounterStatistic | TimeSeriesStatistic | CategoricalStatistic | StatusStatistic;

export interface StatisticsIngestRequest {
  statistics: Statistic[];
}

export interface StatisticsIngestResponse {
  success: boolean;
  message: string;
  ingestedCount: number;
  failedCount: number;
}

export interface RegisteredAppRequest {
  appName: string;
  appUrl: string;
  statisticsEndpoint: string;
  description?: string;
  collectionIntervalMinutes?: number;
}

export interface RegisteredAppResponse {
  success: boolean;
  message: string;
  appName: string;
}

export interface DashboardData {
  totalStatistics: number;
  counters: any[];
  timeseries: any[];
  categorical: any[];
  status: any[];
  bySource: Record<string, number>;
  byMetric: Record<string, number>;
}

export interface StatsByApp {
  apps: Record<string, {
    appName: string;
    totalMetrics: number;
    kpis: any[];
    timeseries: any[];
    categorical: any[];
    status: any[];
    metrics: string[];
    uniqueMetrics: number;
  }>;
  totalApps: number;
  appNames: string[];
}
