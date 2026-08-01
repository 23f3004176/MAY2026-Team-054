<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { inr, inrShort } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import StatCard from '@/components/StatCard.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const pageRef = ref(null)

const categories = computed(() => data.expenseByCategory)
const maxCategory = computed(() => Math.max(...categories.value.map((category) => category.amount), 1))
const netBalance = computed(() => data.collectionStats.collected - data.totalExpenses)
const collectionPct = computed(() =>
  Math.round((data.collectionStats.collected / data.collectionStats.expected) * 100))
const collectionGap = computed(() =>
  Math.max(data.collectionStats.expected - data.collectionStats.collected, 0))
const flaggedExpenses = computed(() => data.expenses.filter((expense) => expense.flagged))
const recentExpenses = computed(() => data.expenses.slice(0, 5))
const paidFlats = computed(() => Math.max(data.society.occupied - data.collectionStats.defaulters, 0))

onMounted(() => {
  data.loadFinance().catch(() => {})

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

  gsap.from(pageRef.value?.querySelectorAll('[data-reveal]') || [], {
    y: 10,
    opacity: 0,
    duration: 0.24,
    ease: 'power2.out',
    stagger: 0.035,
  })
})
</script>

<template>
  <div class="finance-page" ref="pageRef">
    <PageHeader
      title="Financial Dashboard"
      sub="Collections, expenses, defaulters, and category movement for review."
    >
      <template #actions>
        <router-link to="/expenses" class="btn btn-primary">
          <IconSymbol name="expense" :size="17" />
          Add expense
        </router-link>
      </template>
    </PageHeader>

    <div v-if="data.errors.finance" class="notice-strip" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.finance }}
    </div>

    <section class="finance-hero" data-reveal>
      <div>
        <span class="finance-pill">
          <IconSymbol name="bank" :size="16" />
          June 2026 close watch
        </span>
        <h2>{{ inrShort(netBalance) }} net operating balance</h2>
        <p>
          {{ inrShort(data.collectionStats.collected) }} collected against
          {{ inrShort(data.collectionStats.expected) }} expected, with
          {{ inrShort(collectionGap) }} still pending across {{ data.collectionStats.defaulters }} flats.
        </p>
      </div>

      <div class="collection-card" aria-label="Maintenance collection progress">
        <div class="row-between">
          <span>Collection health</span>
          <strong>{{ collectionPct }}%</strong>
        </div>
        <div
          class="progress hero-progress"
          role="progressbar"
          aria-label="Maintenance collection progress"
          :aria-valuenow="collectionPct"
          aria-valuemin="0"
          aria-valuemax="100"
        >
          <span :style="{ width: `${collectionPct}%` }"></span>
        </div>
        <div class="collection-split">
          <span>{{ paidFlats }} paid</span>
          <span>{{ data.collectionStats.defaulters }} pending</span>
        </div>
      </div>
    </section>

    <section class="grid grid-2 grid-3-md metric-grid" data-reveal aria-label="Finance summary">
      <StatCard icon="cash" :value="inrShort(data.collectionStats.collected)" label="Maintenance collected" :sub="`${collectionPct}% of expected`" tone="success" />
      <StatCard icon="expense" :value="inrShort(data.totalExpenses)" label="Total expenses" :sub="`${data.expenses.length} recorded entries`" tone="warn" />
      <StatCard icon="bank" :value="inrShort(netBalance)" label="Net balance" :sub="netBalance >= 0 ? 'Positive cash position' : 'Needs attention'" :tone="netBalance >= 0 ? 'primary' : 'danger'" />
      <StatCard icon="visitors" :value="data.collectionStats.defaulters" label="Defaulters" :sub="`${inrShort(collectionGap)} pending`" tone="danger" />
    </section>

    <section class="finance-layout" data-reveal>
      <article class="card category-panel">
        <div class="panel-head">
          <div>
        <h3>Expenses by category</h3>
            <p>Largest categories stay first so treasury can review spend movement quickly.</p>
          </div>
          <span class="badge badge-info">{{ categories.length }} categories</span>
        </div>

        <div v-if="categories.length" class="category-list">
          <div v-for="category in categories" :key="category.category" class="category-row">
            <div class="row-between">
              <span>{{ category.category }}</span>
              <strong>{{ inr(category.amount) }}</strong>
            </div>
            <div
              class="progress"
              role="progressbar"
              :aria-label="`${category.category} expense share`"
              :aria-valuenow="Math.round((category.amount / maxCategory) * 100)"
              aria-valuemin="0"
              aria-valuemax="100"
            >
              <span :style="{ width: `${Math.max(8, (category.amount / maxCategory) * 100)}%` }"></span>
            </div>
          </div>
        </div>
        <div v-else class="empty-state">
          <IconSymbol name="expense" :size="28" />
          <strong>No expenses recorded</strong>
          <span>Categories will appear once expenses are loaded from the backend.</span>
        </div>
      </article>

      <aside class="card review-panel">
        <div class="panel-head compact">
          <div>
            <h3>Review queue</h3>
            <p>Items that should be checked before reporting.</p>
          </div>
        </div>

        <div class="review-list">
          <article class="review-row danger">
            <span class="review-icon"><IconSymbol name="error" :size="18" /></span>
            <div>
              <strong>{{ flaggedExpenses.length }} flagged expense</strong>
              <small v-if="flaggedExpenses[0]">{{ flaggedExpenses[0].title }} needs a look.</small>
              <small v-else>No expenses are flagged.</small>
            </div>
          </article>
          <article class="review-row warn">
            <span class="review-icon"><IconSymbol name="userCheck" :size="18" /></span>
            <div>
              <strong>{{ data.collectionStats.defaulters }} pending flats</strong>
              <small>{{ inrShort(collectionGap) }} is still pending for this cycle.</small>
            </div>
          </article>
          <article class="review-row info">
            <span class="review-icon"><IconSymbol name="assistant" :size="18" /></span>
            <div>
              <strong>{{ data.expenses.filter((expense) => expense.aiCategorized).length }}/{{ data.expenses.length }} AI categorized</strong>
              <small>Backend entries marked as AI categorized appear here.</small>
            </div>
          </article>
        </div>
      </aside>
    </section>

    <section class="card card-pad-0 recent-panel" data-reveal>
      <div class="recent-head">
        <div>
          <h3>Recent expenses</h3>
          <p>Latest activity with vendor and category context.</p>
        </div>
        <router-link to="/expenses" class="badge badge-muted">
          View all
          <IconSymbol name="chevron" :size="13" />
        </router-link>
      </div>

      <ul v-if="recentExpenses.length" class="list">
        <li v-for="expense in recentExpenses" :key="expense.id" class="list-row expense-row">
          <span class="icon-circle"><IconSymbol name="expense" :size="21" /></span>
          <div class="grow expense-copy">
            <div class="expense-title">{{ expense.title }}</div>
            <div class="faint">{{ expense.vendor }} · {{ expense.category }} · {{ expense.date }}</div>
          </div>
          <div class="expense-meta">
            <strong>{{ inr(expense.amount) }}</strong>
            <span v-if="expense.flagged" class="badge badge-danger">
              <IconSymbol name="error" :size="13" />
              Flagged
            </span>
            <span v-else-if="expense.aiCategorized" class="badge badge-info">
              <IconSymbol name="assistant" :size="13" />
              AI
            </span>
          </div>
        </li>
      </ul>
      <div v-else class="empty-state">
        <IconSymbol name="expense" :size="28" />
        <strong>No recent expenses</strong>
        <span>Add the first backend expense from the expense desk.</span>
      </div>
    </section>
  </div>
</template>

<style scoped>
.finance-page {
  display: grid;
  gap: 16px;
}

.finance-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
  overflow: hidden;
  border-radius: 16px;
  padding: 18px;
  background:
    radial-gradient(circle at 100% 0%, color-mix(in oklch, var(--c-success-soft), white 16%) 0, transparent 34%),
    linear-gradient(135deg, var(--c-primary-soft), #fff 66%);
}

.finance-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.finance-hero h2 {
  max-width: 720px;
  margin-top: 12px;
  font-size: 1.65rem;
  letter-spacing: 0;
}

.finance-hero p {
  max-width: 720px;
  margin: 8px 0 0;
  color: var(--c-text-soft);
}

.collection-card {
  display: grid;
  align-content: center;
  gap: 11px;
  border-radius: 14px;
  padding: 14px;
  background: rgba(255,255,255,0.76);
}

.collection-card span {
  color: var(--c-text-soft);
  font-size: 0.82rem;
  font-weight: 800;
}

.collection-card strong {
  font-size: 1.7rem;
  color: var(--c-primary);
}

.hero-progress {
  height: 10px;
}

.collection-split {
  display: flex;
  justify-content: space-between;
  gap: 10px;
}

.metric-grid {
  gap: 12px;
}

.finance-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 14px;
}

.panel-head,
.recent-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.panel-head {
  margin-bottom: 16px;
}

.panel-head h3,
.recent-head h3 {
  font-size: 1rem;
}

.panel-head p,
.recent-head p {
  margin: 3px 0 0;
  color: var(--c-text-soft);
  font-size: 0.86rem;
}

.category-list,
.review-list {
  display: grid;
  gap: 12px;
}

.category-row {
  display: grid;
  gap: 8px;
}

.category-row span,
.category-row strong {
  font-size: 0.9rem;
}

.category-row span {
  color: var(--c-text-soft);
  font-weight: 800;
}

.review-row {
  display: grid;
  grid-template-columns: 40px minmax(0, 1fr);
  gap: 12px;
  align-items: start;
  border-radius: 14px;
  padding: 12px;
  background: var(--c-surface-muted);
}

.review-row strong,
.review-row small {
  display: block;
}

.review-row small {
  margin-top: 2px;
  color: var(--c-text-soft);
  font-size: 0.8rem;
}

.review-icon {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border-radius: 12px;
  color: var(--c-primary);
  background: var(--c-primary-soft);
}

.review-row.danger .review-icon { color: var(--c-danger); background: var(--c-danger-soft); }
.review-row.warn .review-icon { color: var(--c-warn); background: var(--c-warn-soft); }
.review-row.info .review-icon { color: var(--c-info); background: var(--c-info-soft); }

.recent-head {
  padding: 16px 16px 8px;
}

.expense-row {
  align-items: flex-start;
}

.expense-copy {
  min-width: 0;
}

.expense-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-weight: 800;
}

.expense-row .faint {
  font-size: 0.78rem;
}

.expense-meta {
  display: grid;
  justify-items: end;
  gap: 5px;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.expense-meta strong {
  white-space: nowrap;
}

@media (max-width: 520px) {
  .expense-row {
    flex-wrap: wrap;
  }

  .expense-meta {
    width: 100%;
    justify-items: start;
    padding-left: 54px;
    text-align: left;
  }
}

@media (min-width: 760px) {
  .finance-hero {
    grid-template-columns: minmax(0, 1fr) minmax(260px, 0.34fr);
    padding: 22px;
  }

  .finance-hero h2 {
    font-size: 2rem;
  }

  .finance-layout {
    grid-template-columns: minmax(0, 1.45fr) minmax(280px, 0.55fr);
  }
}
</style>
