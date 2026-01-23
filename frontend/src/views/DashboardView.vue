<script setup lang="ts">
/**
 * Dashboard View
 * 
 * Main dashboard page that displays all statistics
 */

import { ref, onMounted, computed } from 'vue'
import statisticsService from '@/services/statisticsService'
import type { DashboardSummary } from '@/models/statistics'

import KPICard from '@/components/cards/KPICard.vue'
import StatusBadge from '@/components/cards/StatusBadge.vue'
import LineChart from '@/components/charts/LineChart.vue'
import BarChart from '@/components/charts/BarChart.vue'
import PieChart from '@/components/charts/PieChart.vue'
import DataTable from '@/components/tables/DataTable.vue'

const loading = ref(true)
const error = ref<string | null>(null)
const dashboardData = ref<DashboardSummary | null>(null)
const refreshInterval = ref<number | null>(null)

const hasData = computed(() => {
  return dashboardData.value && dashboardData.value.total_statistics > 0
})

async function loadDashboardData() {
  try {
    loading.value = true
    error.value = null
    dashboardData.value = await statisticsService.getDashboardData()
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

onMounted(() => {
  loadDashboardData()
  startAutoRefresh()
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
          <h3>Sample Data Ingestion</h3>
          <pre><code>POST /api/stats/ingest
{
  "statistics": [
    {
      "source_app": "my-app",
      "metric_name": "active_users",
      "timestamp": "2026-01-23T10:00:00Z",
      "value": 1250,
      "unit": "users",
      "aggregation_type": "sum",
      "visualization_hint": "kpi_card"
    }
  ]
}</code></pre>
        </div>
      </div>

      <!-- Dashboard Content -->
      <div v-else class="dashboard-content">
        <!-- Overview Section -->
        <section class="dashboard-section">
          <div class="section-header">
            <h2>Overview</h2>
            <button @click="loadDashboardData" class="btn btn-sm">
              Refresh
            </button>
          </div>
          
          <div class="grid grid-cols-4">
            <KPICard
              label="Total Statistics"
              :value="dashboardData!.total_statistics"
              unit="records"
              color="#667eea"
            />
            <KPICard
              label="Active Sources"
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

        <!-- Counters Section -->
        <section v-if="dashboardData!.counters.length > 0" class="dashboard-section">
          <h2>Key Metrics</h2>
          <div class="grid grid-cols-4">
            <KPICard
              v-for="(counter, index) in dashboardData!.counters.slice(0, 8)"
              :key="index"
              :label="counter.metric_name"
              :value="counter.value"
              :unit="counter.unit"
              color="#667eea"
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

        <!-- Time Series Section -->
        <section v-if="dashboardData!.timeseries.length > 0" class="dashboard-section">
          <h2>Trends</h2>
          <div class="grid grid-cols-2">
            <LineChart
              v-for="(metric, index) in getUniqueTimeSeriesMetrics()"
              :key="index"
              :title="metric"
              :data="getTimeSeriesData(metric)"
              :label="metric"
            />
          </div>
        </section>

        <!-- Categorical Section -->
        <section v-if="dashboardData!.categorical.length > 0" class="dashboard-section">
          <h2>Distribution</h2>
          <div class="grid grid-cols-2">
            <template v-for="(cat, index) in dashboardData!.categorical" :key="index">
              <PieChart
                :title="cat.metric_name"
                :data="cat.categories"
              />
              <BarChart
                :title="`${cat.metric_name} (Bar)`"
                :data="cat.categories"
              />
            </template>
          </div>
        </section>

        <!-- Sources Table -->
        <section class="dashboard-section">
          <DataTable
            title="Statistics by Source"
            :headers="['Source Application', 'Count']"
            :rows="getSourceTableData()"
          />
        </section>
      </div>
    </div>
  </div>
</template>

<script lang="ts">
export default {
  methods: {
    getUniqueTimeSeriesMetrics(): string[] {
      if (!this.dashboardData) return []
      const metrics = new Set(this.dashboardData.timeseries.map((ts: any) => ts.metric_name))
      return Array.from(metrics).slice(0, 4) // Limit to 4 charts
    },
    
    getTimeSeriesData(metricName: string) {
      if (!this.dashboardData) return []
      return this.dashboardData.timeseries
        .filter((ts: any) => ts.metric_name === metricName)
        .map((ts: any) => ({
          timestamp: ts.timestamp,
          value: ts.value
        }))
    },
    
    getSourceTableData(): any[][] {
      if (!this.dashboardData) return []
      return Object.entries(this.dashboardData.by_source)
        .map(([source, count]) => [source, count])
        .sort((a, b) => (b[1] as number) - (a[1] as number))
    }
  }
}
</script>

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
</style>
