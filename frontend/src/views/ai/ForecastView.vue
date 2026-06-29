<script setup>
import { computed } from 'vue'
import { useDataStore } from '@/stores/data'
import { inrShort, inr } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import StatCard from '@/components/StatCard.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()

// simulated 6-month projection
const history = [
  { m: 'Feb', in: 1040000, out: 760000 },
  { m: 'Mar', in: 1060000, out: 820000 },
  { m: 'Apr', in: 1055000, out: 790000 },
  { m: 'May', in: 1070000, out: 880000 },
  { m: 'Jun', in: 982500, out: 191800 },
]
const forecast = [
  { m: 'Jul', in: 1085000, out: 910000, projected: true },
  { m: 'Aug', in: 1090000, out: 940000, projected: true },
  { m: 'Sep', in: 1095000, out: 980000, projected: true },
]
const series = [...history, ...forecast]
const maxVal = computed(() => Math.max(...series.flatMap((s) => [s.in, s.out])))
const closing = computed(() => series.reduce((bal, s) => bal + (s.in - s.out), 850000))
</script>

<template>
  <div>
    <PageHeader title="AI Cash Flow Forecast" sub="Plan society finances proactively" />

    <div class="grid grid-2 grid-3-md mb-16">
      <StatCard icon="bank" :value="inrShort(closing)" label="Projected closing balance (Sep)" tone="primary" />
      <StatCard icon="trendIn" value="+3.1%" label="Inflow trend" tone="success" />
      <StatCard icon="trendOut" value="+8.4%" label="Outflow trend" tone="warn" />
    </div>

    <div class="card mb-16">
      <div class="card-title mb-16">Inflow vs outflow (6-month projection)</div>
      <div class="chart">
        <div v-for="s in series" :key="s.m" class="bar-group" :class="{ projected: s.projected }">
          <div class="bars">
            <div class="bar in" :style="{ height: (s.in / maxVal * 100) + '%' }"></div>
            <div class="bar out" :style="{ height: (s.out / maxVal * 100) + '%' }"></div>
          </div>
          <span class="bar-label">{{ s.m }}</span>
        </div>
      </div>
      <div class="row mt-16" style="gap:16px;font-size:0.8rem">
        <span class="leg"><i class="sw in"></i> Inflow</span>
        <span class="leg"><i class="sw out"></i> Outflow</span>
        <span class="faint">Faded = AI projected</span>
      </div>
    </div>

    <div class="card">
      <div class="card-title mb-8 insight-title"><IconSymbol name="assistant" :size="17" /> AI insights</div>
      <ul class="insights">
        <li><IconSymbol name="error" :size="16" /> Outflow is trending <strong>8.4% higher</strong> than inflow — consider reviewing vendor contracts.</li>
        <li><IconSymbol name="insight" :size="16" /> Maintenance collection dipped in June. Following up with <strong>{{ data.collectionStats.defaulters }} defaulters</strong> could recover ~{{ inr(data.collectionStats.expected - data.collectionStats.collected) }}.</li>
        <li><IconSymbol name="success" :size="16" /> Corpus remains healthy; projected closing balance stays positive through September.</li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.chart { display: flex; align-items: flex-end; gap: 8px; height: 180px; }
.bar-group { flex: 1; display: flex; flex-direction: column; align-items: center; gap: 6px; height: 100%; }
.bars { flex: 1; display: flex; align-items: flex-end; gap: 3px; width: 100%; justify-content: center; }
.bar { width: 42%; border-radius: 4px 4px 0 0; min-height: 4px; }
.bar.in { background: var(--c-primary); }
.bar.out { background: var(--c-warn); }
.bar-group.projected .bar { opacity: .45; }
.bar-label { font-size: 0.72rem; color: var(--c-text-soft); }
.leg { display: inline-flex; align-items: center; gap: 5px; }
.sw { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
.sw.in { background: var(--c-primary); } .sw.out { background: var(--c-warn); }
.insight-title { display: flex; align-items: center; gap: 7px; }
.insights li { display: flex; align-items: flex-start; gap: 8px; padding: 8px 0; border-bottom: 1px solid var(--c-border); font-size: 0.88rem; }
.insights li:last-child { border-bottom: none; }
</style>
