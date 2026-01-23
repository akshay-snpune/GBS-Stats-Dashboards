<script setup lang="ts">
/**
 * Dashboard View
 * 
 * Main dashboard page that displays all statistics organized by application
 */

import { ref, onMounted, onUnmounted, computed } from 'vue'
import statisticsService from '@/services/statisticsService'
import type { DashboardSummary } from '@/models/statistics'

import KPICard from '@/components/cards/KPICard.vue'
import StatusBadge from '@/components/cards/StatusBadge.vue'
import LineChart from '@/components/charts/LineChart.vue'
import PieChart from '@/components/charts/PieChart.vue'
import DataTable from '@/components/tables/DataTable.vue'

const loading = ref(true)
const error = ref<string | null>(null)
const dashboardData = ref<DashboardSummary | null>(null)
const appWiseData = ref<any>(null)
const refreshInterval = ref<number | null>(null)
const viewMode = ref<'overview' | 'by-app'>('by-app')

const hasData = computed(() => {
  return dashboardData.value && dashboardData.value.total_statistics > 0
})

const appColors: Record<string, string> = {
  'user-service': '#667eea',
  'sales-service': '#f093fb',
  'api-gateway': '#4facfe',
  'payment-service': '#43e97b',
  'inventory-service': '#fa709a',
  'analytics-service': '#feca57',
  'database-service': '#48dbfb',
  'cache-service': '#ff6b6b'
}

function getAppColor(appName: string): string {
  return appColors[appName] || '#764ba2'
}

async function loadDashboardData() {
  try {
    loading.value = true
    error.value = null
    
    // Load both overview and app-wise data
    const [overview, byApp] = await Promise.all([
      statisticsService.getDashboardData(),
      statisticsService.getStatisticsByApp()
    ])
    
    dashboardData.value = overview
    appWiseData.value = byApp
  } catch (err: any) {
    error.value = err.message || 'Failed to load dashboard data'
    console.error('Dashboard error:', err)
  } finally {
    loading.value = false
  }
}

function startAutoRefresh() {
  refreshInterval.value = window.setInterval(() => {
    loadDashboardData()
  }, 30000) // Refresh every 30 seconds
}

function stopAutoRefresh() {
  if (refreshInterval.value) {
    clearInterval(refreshInterval.value)
    refreshInterval.value = null
  }
}

function getTimeSeriesDataForApp(appData: any, metricName: string) {
  if (!appData.timeseries) return []
  return appData.timeseries
    .filter((ts: any) => ts.metric_name === metricName)
    .map((ts: any) => ({
      timestamp: ts.timestamp,
      value: ts.value
    }))
    .sort((a: any, b: any) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime())
}

function getUniqueTimeSeriesMetrics(appData: any): string[] {
  if (!appData.timeseries || appData.timeseries.length === 0) return []
  const metrics = new Set(appData.timeseries.map((ts: any) => ts.metric_name))
  return Array.from(metrics) as string[]
}

function getSourceTableData(): any[][] {
  if (!dashboardData.value) return []
  return Object.entries(dashboardData.value.by_source)
    .map(([source, count]) => [source, count])
    .sort((a, b) => (b[1] as number) - (a[1] as number))
}

onMounted(() => {
  loadDashboardData()
  startAutoRefresh()
})

onUnmounted(() => {
  stopAutoRefresh()
})
</script>

<template>
  <div class="dashboard">
    <div class="container">
      <!-- Loading State -->
      <div v-if="loading && !dashboardData" class="loading">
        <p>Loading dashboard data...</p>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="error">
        <p>{{ error }}</p>
        <button @click="loadDashboardData" class="btn">Retry</button>
      </div>

      <!-- Empty State -->
      <div v-else-if="!hasData" class="empty-state">
        <h2>No Statistics Available</h2>
        <p>Start ingesting statistics to see visualizations</p>
        <div class="sample-data">
          <h3>Load Test Data</h3>
          <pre><code>python load_test_data.py</code></pre>
        </div>
      </div>

      <!-- Dashboard Content -->
      <div v-else class="dashboard-content">
        <!-- View Mode Toggle -->
        <div class="view-toggle">
          <button 
            :class="['btn-toggle', { active: viewMode === 'overview' }]"
            @click="viewMode = 'overview'"
          >
            Overview
          </button>
          <button 
            :class="['btn-toggle', { active: viewMode === 'by-app' }]"
            @click="viewMode = 'by-app'"
          >
            By Application
          </button>
          <button @click="loadDashboardData" class="btn btn-sm refresh-btn">
            Refresh
          </button>
        </div>

        <!-- Overview Mode -->
        <div v-if="viewMode === 'overview'" class="overview-mode">
          <!-- Overview Section -->
          <section class="dashboard-section">
            <h2>System Overview</h2>
            <div class="grid grid-cols-4">
              <KPICard
                label="Total Statistics"
                :value="dashboardData!.total_statistics"
                unit="records"
                color="#667eea"
              />
              <KPICard
                label="Active Applications"
                :value="Object.keys(dashboardData!.by_source).length"
                unit="apps"
                color="#764ba2"
              />
              <KPICard
                label="Tracked Metrics"
                :value="Object.keys(dashboardData!.by_metric).length"
                unit="metrics"
                color="#f093fb"
              />
              <KPICard
                label="Counter Metrics"
                :value="dashboardData!.counters.length"
                unit="counters"
                color="#4facfe"
              />
            </div>
          </section>

          <!-- Status Section -->
          <section v-if="dashboardData!.status.length > 0" class="dashboard-section">
            <h2>System Status</h2>
            <div class="grid grid-cols-3">
              <StatusBadge
                v-for="(status, index) in dashboardData!.status"
                :key="index"
                :label="status.metric_name"
                :status="status.status"
                :status-level="status.status_level"
                :message="status.message"
              />
            </div>
          </section>

          <!-- Sources Table -->
          <section class="dashboard-section">
            <DataTable
              title="Statistics by Application"
              :headers="['Application', 'Metrics Count']"
              :rows="getSourceTableData()"
            />
          </section>
        </div>

        <!-- By Application Mode -->
        <div v-else-if="viewMode === 'by-app' && appWiseData" class="by-app-mode">
          <!-- App Summary -->
          <section class="dashboard-section">
            <h2>Applications Summary</h2>
            <div class="grid grid-cols-4">
              <KPICard
                label="Total Applications"
                :value="appWiseData.total_apps"
                unit="apps"
                color="#667eea"
              />
              <KPICard
                label="Total Metrics"
                :value="dashboardData!.total_statistics"
                unit="metrics"
                color="#764ba2"
              />
              <KPICard
                label="Healthy Services"
                :value="dashboardData!.status.filter((s: any) => s.status_level === 'success').length"
                unit="services"
                color="#43e97b"
              />
              <KPICard
                label="Warnings"
                :value="dashboardData!.status.filter((s: any) => s.status_level === 'warning').length"
                unit="issues"
                color="#feca57"
              />
            </div>
          </section>

          <!-- Individual Application Sections -->
          <section 
            v-for="appName in appWiseData.app_names" 
            :key="appName"
            class="app-section"
          >
            <div class="app-header" :style="{ borderLeftColor: getAppColor(appName) }">
              <h2>{{ appName }}</h2>
              <span class="metric-count">{{ appWiseData.apps[appName].total_metrics }} metrics</span>
            </div>

            <div class="app-content">
              <!-- KPIs -->
              <div v-if="appWiseData.apps[appName].kpis.length > 0" class="subsection">
                <h3>Key Metrics</h3>
                <div class="grid grid-cols-4">
                  <KPICard
                    v-for="(kpi, index) in appWiseData.apps[appName].kpis"
                    :key="index"
                    :label="kpi.metric_name"
                    :value="kpi.value"
                    :unit="kpi.unit"
                    :color="getAppColor(appName)"
                  />
                </div>
              </div>

              <!-- Status -->
              <div v-if="appWiseData.apps[appName].status.length > 0" class="subsection">
                <h3>Status</h3>
                <div class="grid grid-cols-3">
                  <StatusBadge
                    v-for="(status, index) in appWiseData.apps[appName].status"
                    :key="index"
                    :label="status.metric_name"
                    :status="status.status"
                    :status-level="status.status_level"
                    :message="status.message"
                  />
                </div>
              </div>

              <!-- Time Series Charts -->
              <div v-if="appWiseData.apps[appName].timeseries.length > 0" class="subsection">
                <h3>Trends</h3>
                <div class="grid grid-cols-2">
                  <LineChart
                    v-for="(metric, index) in getUniqueTimeSeriesMetrics(appWiseData.apps[appName])"
                    :key="index"
                    :title="metric"
                    :data="getTimeSeriesDataForApp(appWiseData.apps[appName], metric)"
                    :label="metric"
                  />
                </div>
              </div>

              <!-- Categorical Charts -->
              <div v-if="appWiseData.apps[appName].categorical.length > 0" class="subsection">
                <h3>Distribution</h3>
                <div class="grid grid-cols-2">
                  <template v-for="(cat, index) in appWiseData.apps[appName].categorical" :key="index">
                    <PieChart
                      :title="cat.metric_name"
                      :data="cat.categories"
                    />
                  </template>
                </div>
              </div>
            </div>
          </section>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard {
  padding: 2rem 0;
}

.dashboard-content {
  display: flex;
  flex-direction: column;
  gap: 3rem;
}

.dashboard-section {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dashboard-section h2 {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2d3748;
  margin: 0;
}

.empty-state {
  text-align: center;
  padding: 4rem 2rem;
}

.empty-state h2 {
  font-size: 2rem;
  color: #2d3748;
  margin-bottom: 0.5rem;
}

.empty-state p {
  color: #718096;
  font-size: 1.125rem;
  margin-bottom: 2rem;
}

.sample-data {
  max-width: 600px;
  margin: 2rem auto;
  text-align: left;
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.sample-data h3 {
  margin-top: 0;
  margin-bottom: 1rem;
  color: #2d3748;
}

.sample-data pre {
  background: #f7fafc;
  padding: 1rem;
  border-radius: 6px;
  overflow-x: auto;
}

.sample-data code {
  font-family: 'Monaco', 'Courier New', monospace;
  font-size: 0.875rem;
  color: #2d3748;
}

.btn-sm {
  padding: 0.5rem 1rem;
  font-size: 0.875rem;
}

/* View Toggle */
.view-toggle {
  display: flex;
  gap: 1rem;
  align-items: center;
  padding: 1rem;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.btn-toggle {
  padding: 0.75rem 1.5rem;
  border: 2px solid #e2e8f0;
  background: white;
  border-radius: 8px;
  font-weight: 600;
  color: #4a5568;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-toggle:hover {
  border-color: #667eea;
  color: #667eea;
}

.btn-toggle.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
}

.refresh-btn {
  margin-left: auto;
}

/* App Sections */
.app-section {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem 2rem;
  background: linear-gradient(to right, #f7fafc, white);
  border-left: 4px solid #667eea;
}

.app-header h2 {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2d3748;
  margin: 0;
  text-transform: capitalize;
}

.metric-count {
  padding: 0.25rem 0.75rem;
  background: #edf2f7;
  border-radius: 12px;
  font-size: 0.875rem;
  font-weight: 600;
  color: #4a5568;
}

.app-content {
  padding: 2rem;
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.subsection {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.subsection h3 {
  font-size: 1.125rem;
  font-weight: 600;
  color: #4a5568;
  margin: 0;
  padding-bottom: 0.5rem;
  border-bottom: 2px solid #e2e8f0;
}

.overview-mode,
.by-app-mode {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}
</style>
