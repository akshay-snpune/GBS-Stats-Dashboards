<script setup lang="ts">
/**
 * Line Chart Component
 * 
 * Displays time-series data as a line chart using Chart.js
 */

import { ref, computed, onMounted, watch } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  type ChartData,
  type ChartOptions
} from 'chart.js'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
)

interface DataPoint {
  timestamp: string
  value: number
}

interface Props {
  title: string
  data: DataPoint[]
  label?: string
  color?: string
}

const props = withDefaults(defineProps<Props>(), {
  label: 'Value',
  color: '#667eea'
})

const chartData = computed<ChartData<'line'>>(() => ({
  labels: props.data.map(d => new Date(d.timestamp).toLocaleTimeString()),
  datasets: [
    {
      label: props.label,
      data: props.data.map(d => d.value),
      borderColor: props.color,
      backgroundColor: props.color + '20',
      tension: 0.4,
      fill: true
    }
  ]
}))

const chartOptions = computed<ChartOptions<'line'>>(() => ({
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: false
    },
    title: {
      display: false
    }
  },
  scales: {
    y: {
      beginAtZero: true
    }
  }
}))
</script>

<template>
  <div class="chart-card">
    <div class="chart-header">
      <h3 class="chart-title">{{ title }}</h3>
    </div>
    <div class="chart-body">
      <Line :data="chartData" :options="chartOptions" />
    </div>
  </div>
</template>

<style scoped>
.chart-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.chart-header {
  margin-bottom: 1rem;
}

.chart-title {
  font-size: 1.125rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.chart-body {
  height: 300px;
}
</style>
