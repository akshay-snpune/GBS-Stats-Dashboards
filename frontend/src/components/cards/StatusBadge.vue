<script setup lang="ts">
/**
 * Status Badge Component
 * 
 * Displays status information with color-coded badge
 */

import type { StatusLevel } from '@/models/statistics'

interface Props {
  label: string
  status: string
  statusLevel: StatusLevel
  message?: string
}

const props = defineProps<Props>()

const statusColors: Record<StatusLevel, string> = {
  success: '#38a169',
  info: '#3182ce',
  warning: '#dd6b20',
  error: '#e53e3e',
  critical: '#9b2c2c'
}

const statusColor = statusColors[props.statusLevel] || statusColors.info
</script>

<template>
  <div class="status-card">
    <div class="status-header">
      <h3 class="status-label">{{ label }}</h3>
      <span class="status-badge" :style="{ backgroundColor: statusColor }">
        {{ status }}
      </span>
    </div>
    
    <p v-if="message" class="status-message">{{ message }}</p>
  </div>
</template>

<style scoped>
.status-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.status-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
}

.status-label {
  font-size: 1rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
  color: white;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.status-message {
  margin: 0;
  font-size: 0.875rem;
  color: #718096;
  line-height: 1.5;
}
</style>
