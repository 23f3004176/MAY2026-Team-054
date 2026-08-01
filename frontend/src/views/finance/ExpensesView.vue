<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { inr, inrShort } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const pageRef = ref(null)
const showAdd = ref(false)
const filter = ref('All')
const saveState = ref('idle')
const form = ref({ title: '', category: 'Maintenance', vendor: '', amount: '' })
const touched = ref({})

const categories = computed(() => [
  'All',
  ...(data.expenseCategories.length
    ? data.expenseCategories.map((category) => category.name)
    : Array.from(new Set(data.expenses.map((expense) => expense.category))).sort()),
])

const filters = computed(() => [
  ...categories.value.map((category) => ({
    key: category,
    label: category,
    count: category === 'All'
      ? data.expenses.length
      : data.expenses.filter((expense) => expense.category === category).length,
  })),
  { key: 'Flagged', label: 'Flagged', count: data.expenses.filter((expense) => expense.flagged).length },
  { key: 'AI', label: 'AI categorized', count: data.expenses.filter((expense) => expense.aiCategorized).length },
])

const filtered = computed(() => {
  if (filter.value === 'All') return data.expenses
  if (filter.value === 'Flagged') return data.expenses.filter((expense) => expense.flagged)
  if (filter.value === 'AI') return data.expenses.filter((expense) => expense.aiCategorized)
  return data.expenses.filter((expense) => expense.category === filter.value)
})

const formErrors = computed(() => {
  const amount = Number(form.value.amount)
  return {
    title: form.value.title.trim() ? '' : 'Expense title is required.',
    vendor: form.value.vendor.trim() ? '' : 'Vendor name is required.',
    amount: amount > 0 ? '' : 'Enter an amount greater than zero.',
  }
})

const hasErrors = computed(() => Object.values(formErrors.value).some(Boolean))
const flaggedTotal = computed(() =>
  data.expenses.filter((expense) => expense.flagged).reduce((sum, expense) => sum + expense.amount, 0))
const aiCategorizedCount = computed(() => data.expenses.filter((expense) => expense.aiCategorized).length)
const willBeFlagged = computed(() => Number(form.value.amount) > 50000)

function openAdd() {
  resetForm()
  showAdd.value = true
}

function resetForm() {
  form.value = { title: '', category: 'Maintenance', vendor: '', amount: '' }
  touched.value = {}
  saveState.value = 'idle'
}

function markTouched(field) {
  touched.value[field] = true
}

async function submit() {
  touched.value = { title: true, vendor: true, amount: true }
  if (hasErrors.value || saveState.value === 'saving') return

  saveState.value = 'saving'
  try {
    await data.addExpense({
      ...form.value,
      amount: Number(form.value.amount),
      aiCategorized: false,
      flagged: Number(form.value.amount) > 50000,
    })
    saveState.value = 'saved'
    window.setTimeout(() => {
      showAdd.value = false
      resetForm()
    }, 700)
  } catch (error) {
    saveState.value = 'idle'
    data.setError('finance', error)
  }
}

onMounted(() => {
  data.loadFinance().catch(() => {})

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

  gsap.from(pageRef.value?.querySelectorAll('[data-reveal]') || [], {
    y: 10,
    opacity: 0,
    duration: 0.22,
    ease: 'power2.out',
    stagger: 0.03,
  })
})
</script>

<template>
  <div class="expenses-page" ref="pageRef">
    <PageHeader title="Expenses" sub="Review, filter, and record society expenses with traceable states.">
      <template #actions>
        <button class="btn btn-primary" type="button" @click="openAdd">
          <IconSymbol name="expense" :size="17" />
          Add expense
        </button>
      </template>
    </PageHeader>

    <div v-if="data.errors.finance" class="notice-strip" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.finance }}
    </div>

    <section class="expense-summary" data-reveal aria-label="Expense review summary">
      <article>
        <span class="summary-icon"><IconSymbol name="expense" :size="20" /></span>
        <div>
          <strong>{{ inrShort(data.totalExpenses) }}</strong>
          <small>Total recorded expenses</small>
        </div>
      </article>
      <article>
        <span class="summary-icon warn"><IconSymbol name="error" :size="20" /></span>
        <div>
          <strong>{{ inrShort(flaggedTotal) }}</strong>
          <small>Flagged for review</small>
        </div>
      </article>
      <article>
        <span class="summary-icon info"><IconSymbol name="assistant" :size="20" /></span>
        <div>
          <strong>{{ aiCategorizedCount }}/{{ data.expenses.length }}</strong>
          <small>AI categorized</small>
        </div>
      </article>
    </section>

    <section class="filter-panel" data-reveal aria-label="Expense filters">
      <div class="tabs">
        <button
          v-for="item in filters"
          :key="item.key"
          type="button"
          class="tab"
          :class="{ active: filter === item.key }"
          :aria-pressed="filter === item.key"
          @click="filter = item.key"
        >
          {{ item.label }}
          <span>{{ item.count }}</span>
        </button>
      </div>
    </section>

    <section class="card card-pad-0 expense-list-card" data-reveal>
      <div class="list-head">
        <div>
          <h3>{{ filter === 'All' ? 'All expenses' : `${filter} expenses` }}</h3>
          <p>{{ filtered.length }} entries match the selected treasury review state.</p>
        </div>
      </div>

      <ul v-if="filtered.length" class="list">
        <li v-for="expense in filtered" :key="expense.id" class="list-row expense-row">
          <span class="icon-circle"><IconSymbol name="expense" :size="21" /></span>
          <div class="grow expense-main">
            <div class="expense-title">{{ expense.title }}</div>
            <div class="expense-sub">
              {{ expense.vendor }} · {{ expense.date }}
              <span v-if="expense.aiCategorized" class="badge badge-info">
                <IconSymbol name="assistant" :size="13" />
                AI categorized
              </span>
              <span v-if="expense.flagged" class="badge badge-danger">
                <IconSymbol name="error" :size="13" />
                Flagged
              </span>
            </div>
          </div>
          <div class="amount-cell">
            <strong>{{ inr(expense.amount) }}</strong>
            <span>{{ expense.category }}</span>
          </div>
        </li>
      </ul>

      <div v-else class="empty-state">
        <IconSymbol name="receiptDoc" :size="28" />
        <strong>No expenses found</strong>
        <span>Try a different filter or record a new expense.</span>
      </div>
    </section>

    <AppModal v-if="showAdd" :title="saveState === 'saved' ? 'Expense saved' : 'Record expense'" @close="showAdd = false">
      <div v-if="saveState === 'saved'" class="save-success" role="status">
        <span><IconSymbol name="success" :size="42" /></span>
        <strong>Expense recorded</strong>
        <p>The finance list has been updated from the backend.</p>
      </div>

      <form v-else class="expense-form" @submit.prevent="submit">
        <label class="field">
          <span>Expense title</span>
          <input
            class="input"
            v-model="form.title"
            placeholder="e.g. Lift quarterly service"
            :aria-invalid="!!(touched.title && formErrors.title)"
            aria-describedby="expense-title-error"
            @blur="markTouched('title')"
          />
          <small v-if="touched.title && formErrors.title" id="expense-title-error" class="field-error">{{ formErrors.title }}</small>
        </label>

        <label class="field">
          <span>Category</span>
          <select class="select" v-model="form.category">
            <option v-for="category in categories.slice(1)" :key="category">{{ category }}</option>
          </select>
        </label>

        <label class="field">
          <span>Vendor</span>
          <input
            class="input"
            v-model="form.vendor"
            placeholder="Vendor name"
            :aria-invalid="!!(touched.vendor && formErrors.vendor)"
            aria-describedby="expense-vendor-error"
            @blur="markTouched('vendor')"
          />
          <small v-if="touched.vendor && formErrors.vendor" id="expense-vendor-error" class="field-error">{{ formErrors.vendor }}</small>
        </label>

        <label class="field">
          <span>Amount</span>
          <input
            class="input"
            type="number"
            min="1"
            inputmode="numeric"
            v-model="form.amount"
            placeholder="0"
            :aria-invalid="!!(touched.amount && formErrors.amount)"
            aria-describedby="expense-amount-error"
            @blur="markTouched('amount')"
          />
          <small v-if="touched.amount && formErrors.amount" id="expense-amount-error" class="field-error">{{ formErrors.amount }}</small>
        </label>

        <div class="form-note">
          <IconSymbol :name="willBeFlagged ? 'error' : 'assistant'" :size="17" />
          <span>
            <template v-if="willBeFlagged">
              This entry will be saved with a flagged review state.
            </template>
            <template v-else>
              Entries above {{ inr(50000) }} are automatically marked for treasury review.
            </template>
          </span>
        </div>

        <button class="btn btn-primary btn-block" type="submit" :disabled="saveState === 'saving'">
          <IconSymbol :name="saveState === 'saving' ? 'ellipsis' : 'success'" :size="17" />
          {{ saveState === 'saving' ? 'Saving expense...' : 'Save expense' }}
        </button>
      </form>
    </AppModal>
  </div>
</template>

<style scoped>
.expenses-page {
  display: grid;
  gap: 16px;
}

.expense-summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 12px;
}

.expense-summary article {
  display: flex;
  align-items: center;
  gap: 12px;
  border: 1px solid var(--c-border);
  border-radius: 16px;
  padding: 14px;
  background: var(--c-surface);
}

.summary-icon {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border-radius: 12px;
  color: var(--c-primary);
  background: var(--c-primary-soft);
}

.summary-icon.warn { color: var(--c-danger); background: var(--c-danger-soft); }
.summary-icon.info { color: var(--c-info); background: var(--c-info-soft); }

.expense-summary strong,
.expense-summary small {
  display: block;
}

.expense-summary strong {
  font-size: 1.3rem;
  font-variant-numeric: tabular-nums;
}

.expense-summary small {
  color: var(--c-text-soft);
  font-size: 0.82rem;
}

.filter-panel {
  overflow-x: auto;
}

.tab {
  display: inline-flex;
  align-items: center;
  gap: 7px;
}

.tab span {
  display: inline-grid;
  place-items: center;
  min-width: 22px;
  height: 22px;
  border-radius: 999px;
  padding: 0 6px;
  background: var(--c-surface-muted);
  color: var(--c-text-soft);
  font-size: 0.72rem;
}

.tab.active span {
  color: var(--c-primary);
  background: #fff;
}

.list-head {
  padding: 16px 16px 8px;
}

.list-head h3 {
  font-size: 1rem;
}

.list-head p {
  margin: 3px 0 0;
  color: var(--c-text-soft);
  font-size: 0.86rem;
}

.expense-row {
  align-items: flex-start;
}

.expense-main {
  min-width: 0;
}

.expense-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-weight: 800;
}

.expense-sub {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  align-items: center;
  margin-top: 2px;
  color: var(--c-text-faint);
  font-size: 0.78rem;
}

.amount-cell {
  display: grid;
  justify-items: end;
  gap: 2px;
  min-width: 112px;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.amount-cell span {
  color: var(--c-text-faint);
  font-size: 0.74rem;
  font-weight: 800;
}

.empty-state {
  display: grid;
  justify-items: center;
  gap: 8px;
  padding: 44px 16px;
  color: var(--c-text-soft);
  text-align: center;
}

.empty-state svg {
  color: var(--c-primary);
}

.expense-form {
  display: grid;
  gap: 14px;
}

.field {
  margin: 0;
}

.field > span {
  display: block;
  margin-bottom: 6px;
  color: var(--c-text-soft);
  font-size: 0.82rem;
  font-weight: 800;
}

.field-error {
  display: block;
  margin-top: 6px;
  color: var(--c-danger);
  font-size: 0.78rem;
  font-weight: 700;
}

.input[aria-invalid="true"] {
  border-color: var(--c-danger);
  box-shadow: 0 0 0 3px var(--c-danger-soft);
}

.form-note {
  display: flex;
  gap: 9px;
  align-items: flex-start;
  border-radius: 14px;
  padding: 12px;
  color: var(--c-info);
  background: var(--c-info-soft);
  font-size: 0.82rem;
  font-weight: 700;
}

.save-success {
  display: grid;
  justify-items: center;
  gap: 8px;
  padding: 24px 0 18px;
  text-align: center;
}

.save-success span {
  display: grid;
  place-items: center;
  width: 66px;
  height: 66px;
  border-radius: 16px;
  color: var(--c-success);
  background: var(--c-success-soft);
}

.save-success p {
  max-width: 38ch;
  margin: 0;
  color: var(--c-text-soft);
}

@media (max-width: 560px) {
  .expense-row {
    flex-wrap: wrap;
  }

  .amount-cell {
    width: 100%;
    justify-items: start;
    padding-left: 54px;
    text-align: left;
  }
}
</style>
