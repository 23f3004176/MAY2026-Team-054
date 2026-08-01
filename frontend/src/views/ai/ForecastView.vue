<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { apiRequest } from '@/services/api'
import { inrShort, inr } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const pageRef = ref(null)
const forecastData = ref(null)
const loading = ref(false)
const error = ref('')

const series = computed(() => {
  if (!forecastData.value) return []
  const historical = forecastData.value.historical_months.map((month, index) => ({
    month,
    inflow: forecastData.value.historical_collections[index] || 0,
    outflow: forecastData.value.historical_expenses[index] || 0,
    projected: false,
  }))
  const projected = forecastData.value.projected_labels.map((month, index) => ({
    month,
    inflow: forecastData.value.projected_collections[index] || 0,
    outflow: forecastData.value.projected_expenses[index] || 0,
    projected: true,
  }))
  return [...historical, ...projected]
})
const maxVal = computed(() => Math.max(1, ...series.value.flatMap((item) => [item.inflow, item.outflow])))
const closing = computed(() => series.value.reduce((balance, item) => balance + (item.inflow - item.outflow), 850000))
const recoveryGap = computed(() => data.collectionStats.expected - data.collectionStats.collected)
const chartSummary = computed(() =>
  series.value.length
    ? `Forecast compares inflow and outflow across backend history and ${forecastData.value?.projected_labels.length || 0} projected periods. Projected closing balance is ${inr(closing.value)}.`
    : 'Forecast loads backend finance history and projected collections.')
const insights = computed(() => [
  {
    icon: 'error',
    tone: 'warn',
    title: 'Outflow pressure rising',
    body: 'Projected vendor and operating costs rise through September. Review recurring contracts before the next billing cycle.',
  },
  {
    icon: 'insight',
    tone: 'info',
    title: 'Collection recovery opportunity',
    body: `Following up with ${data.collectionStats.defaulters} defaulters can recover about ${inr(recoveryGap.value)}.`,
  },
  {
    icon: 'success',
    tone: 'success',
    title: 'Corpus remains positive',
    body: `Projected closing balance remains healthy at ${inrShort(closing.value)} if collections normalize in July.`,
  },
])

function barHeight(value) {
  return `${Math.max(6, Math.round((value / maxVal.value) * 100))}%`
}

async function loadForecast() {
  loading.value = true
  error.value = ''
  try {
    const [forecastResult] = await Promise.all([
      apiRequest('/ai/finance/forecast?periods_ahead=3'),
      data.loadFinance().catch(() => {}),
    ])
    forecastData.value = forecastResult.data
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadForecast()
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

  gsap.from(pageRef.value?.querySelectorAll('[data-reveal]') || [], {
    y: 8,
    opacity: 0,
    duration: 0.2,
    ease: 'power2.out',
    stagger: 0.025,
  })
})
</script>

<template>
  <div class="forecast-page" ref="pageRef">
    <PageHeader title="AI Cash Flow Forecast" sub="Projected inflow, outflow, and treasury risk signals." />

    <section class="forecast-hero" data-reveal>
      <div>
        <span class="forecast-pill">
          <IconSymbol name="forecast" :size="16" />
          September projection
        </span>
        <h2>{{ inrShort(closing) }} projected closing balance</h2>
        <p>Backend forecast uses collection and expense history without requiring a Gemini key.</p>
      </div>
      <div class="forecast-stats">
        <div>
          <span>Inflow trend</span>
          <strong>{{ forecastData?.method === 'linear_regression' ? 'Trend' : 'Flat' }}</strong>
        </div>
        <div>
          <span>Outflow trend</span>
          <strong>{{ forecastData?.projected_labels?.length || 0 }} mo</strong>
        </div>
      </div>
    </section>

    <div v-if="loading" class="notice-strip" role="status" data-reveal>
      <IconSymbol name="ellipsis" :size="18" />
      Loading forecast...
    </div>
    <div v-if="error" class="notice-strip error" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ error }}
    </div>

    <section class="chart-card card" data-reveal>
      <div class="chart-head">
        <div>
          <h3>Inflow vs outflow</h3>
          <p>{{ chartSummary }}</p>
        </div>
        <div class="legend" aria-hidden="true">
          <span><i class="sw inflow"></i>Inflow</span>
          <span><i class="sw outflow"></i>Outflow</span>
        </div>
      </div>

      <div class="chart" role="img" :aria-label="chartSummary">
        <div v-for="item in series" :key="item.month" class="bar-group" :class="{ projected: item.projected }">
          <div class="bars">
            <span
              class="bar inflow"
              :style="{ height: barHeight(item.inflow) }"
              :title="`${item.month} inflow ${inr(item.inflow)}`"
            ></span>
            <span
              class="bar outflow"
              :style="{ height: barHeight(item.outflow) }"
              :title="`${item.month} outflow ${inr(item.outflow)}`"
            ></span>
          </div>
          <strong>{{ item.month }}</strong>
          <small v-if="item.projected">Projected</small>
        </div>
      </div>
    </section>

    <section class="insight-grid" data-reveal>
      <article v-for="insight in insights" :key="insight.title" class="insight-card" :class="insight.tone">
        <span class="icon-circle">
          <IconSymbol :name="insight.icon" :size="20" />
        </span>
        <div>
          <h3>{{ insight.title }}</h3>
          <p>{{ insight.body }}</p>
        </div>
      </article>
    </section>
  </div>
</template>

<style scoped>
.forecast-page {
  display: grid;
  gap: 16px;
}

.forecast-hero {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.forecast-pill,
.forecast-stats,
.chart-head,
.legend,
.legend span,
.notice-strip,
.insight-card {
  display: flex;
  align-items: center;
  gap: 8px;
}

.notice-strip {
  border-radius: 12px;
  padding: 11px 12px;
  background: var(--c-info-soft);
  color: var(--c-info);
  font-size: 0.86rem;
  font-weight: 700;
}

.notice-strip.error {
  background: var(--c-danger-soft);
  color: var(--c-danger);
}

.forecast-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.forecast-hero h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.forecast-hero p,
.forecast-stats span,
.chart-head p,
.insight-card p,
.bar-group small {
  margin: 0;
  color: var(--c-text-soft);
}

.forecast-hero p {
  margin-top: 6px;
  max-width: 62ch;
}

.forecast-stats {
  align-items: stretch;
}

.forecast-stats div {
  flex: 1;
  min-height: 86px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.forecast-stats span,
.bar-group small,
.chart-head p {
  font-size: 0.84rem;
}

.forecast-stats strong {
  display: block;
  margin-top: 12px;
  font-size: 1.45rem;
  font-variant-numeric: tabular-nums;
}

.chart-card {
  display: grid;
  gap: 18px;
}

.chart-head {
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.chart-head h3,
.insight-card h3 {
  font-size: 1.02rem;
}

.chart-head p {
  max-width: 78ch;
  margin-top: 4px;
}

.legend {
  flex-wrap: wrap;
  color: var(--c-text-soft);
  font-size: 0.82rem;
  font-weight: 700;
}

.sw {
  width: 12px;
  height: 12px;
  border-radius: 3px;
  display: inline-block;
}

.sw.inflow,
.bar.inflow {
  background: var(--c-primary);
}

.sw.outflow,
.bar.outflow {
  background: var(--c-warn);
}

.chart {
  display: flex;
  align-items: stretch;
  gap: 8px;
  min-height: 230px;
}

.bar-group {
  flex: 1;
  min-width: 42px;
  display: grid;
  grid-template-rows: 1fr auto auto;
  gap: 6px;
  text-align: center;
}

.bar-group.projected .bar {
  opacity: 0.46;
}

.bars {
  display: flex;
  align-items: flex-end;
  justify-content: center;
  gap: 4px;
  min-height: 190px;
  border-bottom: 1px solid var(--c-border);
}

.bar {
  width: min(42%, 24px);
  min-height: 6px;
  border-radius: 5px 5px 0 0;
}

.bar-group strong {
  color: var(--c-text-soft);
  font-size: 0.78rem;
}

.insight-grid {
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
}

.insight-card {
  align-items: flex-start;
  border: 1px solid var(--c-border);
  border-radius: 16px;
  padding: 16px;
  background: var(--c-surface);
  box-shadow: var(--shadow-sm);
}

.insight-card.warn .icon-circle {
  background: var(--c-warn-soft);
  color: var(--c-warn);
}

.insight-card.info .icon-circle {
  background: var(--c-info-soft);
  color: var(--c-info);
}

.insight-card.success .icon-circle {
  background: var(--c-success-soft);
  color: var(--c-success);
}

.insight-card p {
  margin-top: 5px;
  font-size: 0.9rem;
}

@media (min-width: 760px) {
  .forecast-hero {
    grid-template-columns: 1fr 300px;
    align-items: center;
  }
}

@media (max-width: 640px) {
  .chart-head,
  .forecast-stats {
    flex-wrap: wrap;
  }

  .chart {
    overflow-x: auto;
    padding-bottom: 4px;
  }
}
</style>
