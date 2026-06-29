<script setup>
import { computed } from 'vue'
import { useDataStore } from '@/stores/data'
import { inr, inrShort } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import StatCard from '@/components/StatCard.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const cats = computed(() => data.expenseByCategory)
const maxCat = computed(() => Math.max(...cats.value.map((c) => c.amount), 1))
const net = computed(() => data.collectionStats.collected - data.totalExpenses)
const collectionPct = computed(() =>
  Math.round((data.collectionStats.collected / data.collectionStats.expected) * 100))
</script>

<template>
  <div>
    <PageHeader title="Financial Dashboard" sub="Society financial health at a glance" />

    <div class="grid grid-2 grid-3-md mb-16">
      <StatCard icon="cash" :value="inrShort(data.collectionStats.collected)" label="Maintenance collected" tone="success" />
      <StatCard icon="expense" :value="inrShort(data.totalExpenses)" label="Total expenses" tone="warn" />
      <StatCard icon="bank" :value="inrShort(net)" label="Net balance" :tone="net >= 0 ? 'primary' : 'danger'" />
      <StatCard icon="visitors" :value="data.collectionStats.defaulters" label="Defaulters" tone="danger" />
    </div>

    <div class="card mb-16">
      <div class="row-between mb-8">
        <span class="card-title">Maintenance collection</span>
        <span class="badge badge-success">{{ collectionPct }}%</span>
      </div>
      <div class="progress"><span :style="{ width: collectionPct + '%' }"></span></div>
      <div class="row-between mt-8 faint" style="font-size:0.8rem">
        <span>Collected {{ inr(data.collectionStats.collected) }}</span>
        <span>Target {{ inr(data.collectionStats.expected) }}</span>
      </div>
    </div>

    <div class="card mb-16">
      <div class="card-title mb-16">Expenses by category</div>
      <div v-for="c in cats" :key="c.category" class="cat-row">
        <div class="row-between mb-8">
          <span style="font-weight:600">{{ c.category }}</span>
          <span class="muted">{{ inr(c.amount) }}</span>
        </div>
        <div class="progress mb-16"><span :style="{ width: (c.amount / maxCat * 100) + '%' }"></span></div>
      </div>
    </div>

    <div class="card card-pad-0">
      <div class="row-between" style="padding:16px 16px 8px">
        <span class="card-title">Recent expenses</span>
        <router-link to="/expenses" class="badge badge-muted">View all <IconSymbol name="chevron" :size="13" /></router-link>
      </div>
      <ul class="list">
        <li v-for="e in data.expenses.slice(0, 4)" :key="e.id" class="list-row">
          <span class="icon-circle"><IconSymbol name="expense" :size="21" /></span>
          <div class="grow">
            <div style="font-weight:600">{{ e.title }}</div>
            <div class="faint" style="font-size:0.78rem">{{ e.category }} · {{ e.date }}</div>
          </div>
          <strong>{{ inr(e.amount) }}</strong>
        </li>
      </ul>
    </div>
  </div>
</template>
