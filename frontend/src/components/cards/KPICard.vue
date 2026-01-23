<script setup lang="ts">
/**
 * KPI Card Component
 * 
 * Displays a key performance indicator with value, label, and optional trend
 */

interface Props {
  label: string
  value: number | string
  unit?: string
  trend?: 'up' | 'down' | 'neutral'
  trendValue?: string
  color?: string
}

const props = withDefaults(defineProps<Props>(), {
  unit: '',
  trend: 'neutral',
  trendValue: '',
  color: '#667eea'
})
</script>

<template>
  <div class="kpi-card">
    <div class="kpi-header">
      <h3 class="kpi-label">{{ label }}</h3>
    </div>
    
    <div class="kpi-body">
      <div class="kpi-value" :style="{ color: color }">
        {{ value }}
        <span v-if="unit" class="kpi-unit">{{ unit }}</span>
      </div>
      
      <div v-if="trendValue" class="kpi-trend" :class="`trend-${trend}`">
        <span class="trend-icon">
          {{ trend === 'up' ? '↑' : trend === 'down' ? '↓' : '→' }}
        </span>
        {{ trendValue }}
      </div>
    </div>
  </div>
</template>

<style scoped>
.kpi-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: transform 0.2s, box-shadow 0.2s;
}

.kpi-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
}

.kpi-header {
  margin-bottom: 1rem;
}

.kpi-label {
  font-size: 0.875rem;
  font-weight: 500;
  color: #718096;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin: 0;
}

.kpi-body {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.kpi-value {
  font-size: 2.5rem;
  font-weight: 700;
  line-height: 1;
  display: flex;
  align-items: baseline;
  gap: 0.5rem;
}

.kpi-unit {
  font-size: 1.25rem;
  font-weight: 500;
  opacity: 0.7;
}

.kpi-trend {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.875rem;
  font-weight: 500;
}

.trend-icon {
  font-size: 1.125rem;
}

.trend-up {
  color: #38a169;
}

.trend-down {
  color: #e53e3e;
}

.trend-neutral {
  color: #718096;
}
</style>
