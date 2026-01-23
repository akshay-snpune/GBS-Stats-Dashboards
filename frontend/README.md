# Frontend - Vue 3 TypeScript Dashboard

## 🏗️ Architecture

### Project Structure
```
frontend/
├── src/
│   ├── main.ts                      # Application entry point
│   ├── App.vue                      # Root component
│   ├── assets/
│   │   └── main.css                 # Global styles
│   ├── components/
│   │   ├── cards/
│   │   │   ├── KPICard.vue         # Key performance indicator card
│   │   │   └── StatusBadge.vue     # Status indicator component
│   │   ├── charts/
│   │   │   ├── LineChart.vue       # Time-series line chart
│   │   │   ├── BarChart.vue        # Categorical bar chart
│   │   │   └── PieChart.vue        # Distribution pie chart
│   │   └── tables/
│   │       └── DataTable.vue       # Sortable data table
│   ├── views/
│   │   └── DashboardView.vue       # Main dashboard page
│   ├── services/
│   │   └── statisticsService.ts    # API service layer
│   └── models/
│       └── statistics.ts            # TypeScript interfaces
├── index.html
├── package.json
├── vite.config.ts
└── tsconfig.json
```

## 🚀 Getting Started

### Prerequisites
- Node.js 18 or higher
- npm or yarn

### Installation

1. Install dependencies:
```bash
npm install
```

### Running the Development Server

```bash
npm run dev
```

Frontend will start at: **http://localhost:5173**

The development server includes:
- Hot Module Replacement (HMR)
- Proxy to backend API (localhost:8000)
- TypeScript type checking

### Building for Production

```bash
npm run build
```

Build output will be in the `dist/` directory.

### Preview Production Build

```bash
npm run preview
```

## 📊 Dashboard Features

### Dynamic Visualization

The dashboard automatically selects visualization types based on backend hints:

| Statistic Type | Visualization |
|----------------|---------------|
| Counter | KPI Card |
| Time Series | Line Chart |
| Categorical | Pie Chart + Bar Chart |
| Status | Status Badge |

### Component Architecture

#### 1. KPI Card
Displays key metrics with large, readable values:
```vue
<KPICard
  label="Active Users"
  :value="1250"
  unit="users"
  trend="up"
  trendValue="+12%"
  color="#667eea"
/>
```

**Props:**
- `label`: Metric name
- `value`: Numeric or string value
- `unit`: Optional unit (users, USD, etc.)
- `trend`: Optional trend indicator (up/down/neutral)
- `trendValue`: Optional trend percentage
- `color`: Optional color override

#### 2. Status Badge
Shows system status with color-coded badges:
```vue
<StatusBadge
  label="API Gateway"
  status="healthy"
  status-level="success"
  message="All systems operational"
/>
```

**Props:**
- `label`: Component name
- `status`: Status text
- `statusLevel`: Severity (success/info/warning/error/critical)
- `message`: Optional description

#### 3. Line Chart
Displays time-series trends:
```vue
<LineChart
  title="Daily Revenue"
  :data="timeSeriesData"
  label="Revenue"
  color="#667eea"
/>
```

**Props:**
- `title`: Chart title
- `data`: Array of `{ timestamp, value }` objects
- `label`: Dataset label
- `color`: Optional line color

#### 4. Bar Chart
Shows categorical comparisons:
```vue
<BarChart
  title="Sales by Category"
  :data="{ electronics: 12500, clothing: 8300 }"
  color="#667eea"
/>
```

**Props:**
- `title`: Chart title
- `data`: Object mapping categories to values
- `color`: Optional bar color

#### 5. Pie Chart
Visualizes distributions:
```vue
<PieChart
  title="User Types"
  :data="{ free: 850, premium: 320, enterprise: 80 }"
  :colors="['#667eea', '#764ba2', '#f093fb']"
/>
```

**Props:**
- `title`: Chart title
- `data`: Object mapping categories to values
- `colors`: Optional array of colors

#### 6. Data Table
Sortable table with pagination:
```vue
<DataTable
  title="Statistics by Source"
  :headers="['Source', 'Count']"
  :rows="tableData"
  :pageSize="10"
/>
```

**Props:**
- `title`: Table title
- `headers`: Array of column headers
- `rows`: 2D array of row data
- `pageSize`: Optional rows per page (default: 10)

## 🔌 API Service Layer

The `statisticsService` provides typed access to backend APIs:

```typescript
import statisticsService from '@/services/statisticsService'

// Get dashboard data
const dashboard = await statisticsService.getDashboardData()

// Get raw statistics
const stats = await statisticsService.getRawStatistics({
  source_app: 'my-app',
  limit: 100
})

// Get aggregated statistics
const aggregated = await statisticsService.getAggregatedStatistics({
  metric_name: 'daily_revenue',
  time_window_minutes: 60
})

// Ingest statistics
await statisticsService.ingestStatistics([
  {
    source_app: 'my-app',
    metric_name: 'active_users',
    timestamp: new Date().toISOString(),
    value: 1250,
    unit: 'users',
    aggregation_type: 'sum',
    visualization_hint: 'kpi_card'
  }
])
```

## 📝 TypeScript Types

All statistics types are defined in [`statistics.ts`](src/models/statistics.ts):

```typescript
import type {
  BaseStatistic,
  CounterStatistic,
  TimeSeriesStatistic,
  CategoricalStatistic,
  StatusStatistic,
  DashboardSummary
} from '@/models/statistics'
```

### Type Safety

All components use TypeScript for:
- Props validation
- API response typing
- Event handling
- Service methods

Example:
```typescript
interface Props {
  label: string
  value: number | string
  unit?: string
}

const props = withDefaults(defineProps<Props>(), {
  unit: ''
})
```

## 🎨 Styling

### Global Styles
Global styles are in [`main.css`](src/assets/main.css):
- Utility classes (grid, cards)
- Responsive breakpoints
- Color palette
- Typography

### Component Styles
Components use scoped styles:
```vue
<style scoped>
.kpi-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
}
</style>
```

### Responsive Design
All components are mobile-friendly:
- Grid layouts collapse on small screens
- Charts adjust to container width
- Tables scroll horizontally on mobile

## 🔄 Auto-Refresh

The dashboard automatically refreshes every 30 seconds:
```typescript
onMounted(() => {
  loadDashboardData()
  startAutoRefresh() // Refreshes every 30s
})
```

## 🛠️ Development

### Component Guidelines

1. **Use Composition API**: All components use `<script setup>`
2. **Type Everything**: Strong TypeScript usage
3. **Props Documentation**: JSDoc comments for all props
4. **Reusable**: Components should be generic and reusable
5. **Responsive**: Mobile-first design

### Adding New Components

1. Create component in appropriate directory
2. Define TypeScript interface for props
3. Add JSDoc documentation
4. Use scoped styles
5. Export and use in views

Example:
```vue
<script setup lang="ts">
/**
 * My Component
 * 
 * Description of what this component does
 */

interface Props {
  title: string
  data: any[]
}

const props = defineProps<Props>()
</script>

<template>
  <div class="my-component">
    <!-- Component markup -->
  </div>
</template>

<style scoped>
/* Component styles */
</style>
```

## 📦 Dependencies

### Core
- **Vue 3**: Progressive JavaScript framework
- **Vue Router**: Official router
- **TypeScript**: Type safety

### Visualization
- **Chart.js**: Chart library
- **vue-chartjs**: Vue wrapper for Chart.js

### HTTP
- **Axios**: HTTP client

### Build
- **Vite**: Fast build tool
- **vue-tsc**: TypeScript checker for Vue

## 🔒 Best Practices

1. **Type Safety**: Always use TypeScript types
2. **Error Handling**: Catch and display API errors
3. **Loading States**: Show loading indicators
4. **Empty States**: Handle no-data scenarios
5. **Accessibility**: Use semantic HTML
6. **Performance**: Lazy load heavy components

## 📚 Additional Resources

- [Vue 3 Documentation](https://vuejs.org/)
- [TypeScript Documentation](https://www.typescriptlang.org/)
- [Chart.js Documentation](https://www.chartjs.org/)
- [Vite Documentation](https://vitejs.dev/)
