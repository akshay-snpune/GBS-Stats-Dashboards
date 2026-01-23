<script setup lang="ts">
/**
 * Data Table Component
 * 
 * Displays tabular data with sorting and pagination
 */

import { ref, computed } from 'vue'

interface Props {
  title: string
  headers: string[]
  rows: any[][]
  pageSize?: number
}

const props = withDefaults(defineProps<Props>(), {
  pageSize: 10
})

const currentPage = ref(0)
const sortColumn = ref<number | null>(null)
const sortDirection = ref<'asc' | 'desc'>('asc')

const totalPages = computed(() => 
  Math.ceil(props.rows.length / props.pageSize)
)

const sortedRows = computed(() => {
  if (sortColumn.value === null) return props.rows

  const sorted = [...props.rows].sort((a, b) => {
    const aVal = a[sortColumn.value!]
    const bVal = b[sortColumn.value!]

    if (typeof aVal === 'number' && typeof bVal === 'number') {
      return sortDirection.value === 'asc' ? aVal - bVal : bVal - aVal
    }

    const aStr = String(aVal)
    const bStr = String(bVal)
    return sortDirection.value === 'asc' 
      ? aStr.localeCompare(bStr)
      : bStr.localeCompare(aStr)
  })

  return sorted
})

const paginatedRows = computed(() => {
  const start = currentPage.value * props.pageSize
  const end = start + props.pageSize
  return sortedRows.value.slice(start, end)
})

function toggleSort(columnIndex: number) {
  if (sortColumn.value === columnIndex) {
    sortDirection.value = sortDirection.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortColumn.value = columnIndex
    sortDirection.value = 'asc'
  }
}

function nextPage() {
  if (currentPage.value < totalPages.value - 1) {
    currentPage.value++
  }
}

function previousPage() {
  if (currentPage.value > 0) {
    currentPage.value--
  }
}
</script>

<template>
  <div class="table-card">
    <div class="table-header">
      <h3 class="table-title">{{ title }}</h3>
    </div>
    
    <div class="table-container">
      <table class="data-table">
        <thead>
          <tr>
            <th 
              v-for="(header, index) in headers" 
              :key="index"
              @click="toggleSort(index)"
              class="sortable"
            >
              {{ header }}
              <span v-if="sortColumn === index" class="sort-icon">
                {{ sortDirection === 'asc' ? '↑' : '↓' }}
              </span>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, rowIndex) in paginatedRows" :key="rowIndex">
            <td v-for="(cell, cellIndex) in row" :key="cellIndex">
              {{ cell }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    
    <div v-if="totalPages > 1" class="table-pagination">
      <button 
        @click="previousPage" 
        :disabled="currentPage === 0"
        class="btn btn-sm"
      >
        Previous
      </button>
      <span class="page-info">
        Page {{ currentPage + 1 }} of {{ totalPages }}
      </span>
      <button 
        @click="nextPage" 
        :disabled="currentPage >= totalPages - 1"
        class="btn btn-sm"
      >
        Next
      </button>
    </div>
  </div>
</template>

<style scoped>
.table-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.table-header {
  margin-bottom: 1rem;
}

.table-title {
  font-size: 1.125rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.table-container {
  overflow-x: auto;
  margin-bottom: 1rem;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table thead {
  background: #f7fafc;
}

.data-table th {
  padding: 0.75rem 1rem;
  text-align: left;
  font-weight: 600;
  color: #2d3748;
  border-bottom: 2px solid #e2e8f0;
  cursor: pointer;
  user-select: none;
}

.data-table th.sortable:hover {
  background: #edf2f7;
}

.sort-icon {
  margin-left: 0.5rem;
  color: #667eea;
}

.data-table td {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid #e2e8f0;
  color: #4a5568;
}

.data-table tbody tr:hover {
  background: #f7fafc;
}

.table-pagination {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 1rem;
  border-top: 1px solid #e2e8f0;
}

.btn-sm {
  padding: 0.375rem 0.75rem;
  font-size: 0.875rem;
}

.page-info {
  color: #718096;
  font-size: 0.875rem;
}
</style>
