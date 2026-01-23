/**
 * Statistics API service
 * 
 * Handles all communication with the backend statistics API
 */

import axios, { type AxiosInstance } from 'axios'
import type { DashboardSummary, BaseStatistic } from '@/models/statistics'

class StatisticsService {
  private api: AxiosInstance

  constructor() {
    this.api = axios.create({
      baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json'
      }
    })
  }

  /**
   * Get dashboard summary data
   */
  async getDashboardData(): Promise<DashboardSummary> {
    const response = await this.api.get<DashboardSummary>('/stats/dashboard')
    return response.data
  }

  /**
   * Get raw statistics with optional filtering
   */
  async getRawStatistics(params?: {
    source_app?: string
    metric_name?: string
    limit?: number
    offset?: number
  }): Promise<BaseStatistic[]> {
    const response = await this.api.get<BaseStatistic[]>('/stats/raw', { params })
    return response.data
  }

  /**
   * Get aggregated statistics
   */
  async getAggregatedStatistics(params?: {
    metric_name?: string
    source_app?: string
    time_window_minutes?: number
  }): Promise<any> {
    const response = await this.api.get('/stats/aggregated', { params })
    return response.data
  }

  /**
   * Ingest new statistics
   */
  async ingestStatistics(statistics: BaseStatistic[]): Promise<{
    success: boolean
    message: string
    ingested_count: number
    failed_count: number
  }> {
    const response = await this.api.post('/stats/ingest', { statistics })
    return response.data
  }

  /**
   * List available metrics
   */
  async listMetrics(): Promise<{
    metrics: string[]
    sources: string[]
    total_metrics: number
    total_sources: number
  }> {
    const response = await this.api.get('/stats/metrics')
    return response.data
  }

  /**
   * Get statistics organized by application
   */
  async getStatisticsByApp(): Promise<{
    apps: Record<string, any>
    total_apps: number
    app_names: string[]
  }> {
    const response = await this.api.get('/stats/by-app')
    return response.data
  }

  /**
   * Register a new application
   */
  async registerApplication(data: {
    app_name: string
    app_url: string
    statistics_endpoint: string
    description?: string
    collection_interval_minutes?: number
  }): Promise<any> {
    const response = await this.api.post('/apps/register', data)
    return response.data
  }

  /**
   * List registered applications
   */
  async listApplications(): Promise<any[]> {
    const response = await this.api.get('/apps/')
    return response.data
  }
}

export const statisticsService = new StatisticsService()
export default statisticsService
