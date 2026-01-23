/**
 * Statistics type definitions matching backend signatures
 */

export enum AggregationType {
  SUM = 'sum',
  AVERAGE = 'avg',
  COUNT = 'count',
  MIN = 'min',
  MAX = 'max',
  LAST = 'last',
  FIRST = 'first'
}

export enum VisualizationHint {
  LINE_CHART = 'line_chart',
  BAR_CHART = 'bar_chart',
  PIE_CHART = 'pie_chart',
  KPI_CARD = 'kpi_card',
  TABLE = 'table',
  STATUS_BADGE = 'status_badge',
  GAUGE = 'gauge'
}

export enum StatusLevel {
  SUCCESS = 'success',
  INFO = 'info',
  WARNING = 'warning',
  ERROR = 'error',
  CRITICAL = 'critical'
}

export interface BaseStatistic {
  source_app: string
  metric_name: string
  timestamp: string
  value: any
  unit: string
  aggregation_type: AggregationType
  visualization_hint: VisualizationHint
  tags?: Record<string, string>
  metadata?: Record<string, any>
}

export interface CounterStatistic extends BaseStatistic {
  value: number
  increment?: number
}

export interface TimeSeriesStatistic extends BaseStatistic {
  value: number
  interval: string
  period_start?: string
  period_end?: string
  cumulative?: boolean
}

export interface CategoricalStatistic extends BaseStatistic {
  value: Record<string, number>
  total?: number
  top_n?: number
}

export interface StatusStatistic extends BaseStatistic {
  value: string
  status_level: StatusLevel
  message?: string
  related_metrics?: Record<string, number>
  threshold_config?: Record<string, number>
}

export interface DashboardSummary {
  total_statistics: number
  counters: Array<{
    metric_name: string
    value: number
    unit: string
    source_app: string
  }>
  timeseries: Array<{
    metric_name: string
    value: number
    timestamp: string
    unit: string
    source_app: string
  }>
  categorical: Array<{
    metric_name: string
    categories: Record<string, number>
    unit: string
    source_app: string
  }>
  status: Array<{
    metric_name: string
    status: string
    status_level: StatusLevel
    message?: string
    source_app: string
  }>
  by_source: Record<string, number>
  by_metric: Record<string, number>
}
