<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { useRouter } from 'vue-router'
import { inr } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const router = useRouter()
const pageRef = ref(null)
const state = ref('idle')
const progress = ref(0)
const extracted = ref(null)
const touched = ref({ title: false, vendor: false, amount: false })

const samples = [
  { title: 'Generator diesel refill', vendor: 'IndianOil', amount: 12400, category: 'Utilities', date: '2026-06-30' },
  { title: 'Garden plants and manure', vendor: 'GreenThumb', amount: 5600, category: 'Maintenance', date: '2026-06-30' },
  { title: 'CCTV camera replacement', vendor: 'SecureForce', amount: 9800, category: 'Repairs', date: '2026-06-30' },
]
const formErrors = computed(() => ({
  title: touched.value.title && !extracted.value?.title?.trim() ? 'Title is required.' : '',
  vendor: touched.value.vendor && !extracted.value?.vendor?.trim() ? 'Vendor is required.' : '',
  amount: touched.value.amount && Number(extracted.value?.amount) <= 0 ? 'Amount must be greater than zero.' : '',
}))
const hasErrors = computed(() => Object.values(formErrors.value).some(Boolean))

function scan() {
  state.value = 'scanning'
  progress.value = 12
  window.setTimeout(() => { progress.value = 44 }, 260)
  window.setTimeout(() => { progress.value = 76 }, 620)
  window.setTimeout(() => {
    extracted.value = { ...samples[data.expenses.length % samples.length] }
    touched.value = { title: false, vendor: false, amount: false }
    progress.value = 100
    state.value = 'review'
  }, 980)
}

function save() {
  touched.value = { title: true, vendor: true, amount: true }
  if (hasErrors.value) return

  data.addExpense({
    ...extracted.value,
    title: extracted.value.title.trim(),
    vendor: extracted.value.vendor.trim(),
    amount: Number(extracted.value.amount),
    aiCategorized: true,
  })
  state.value = 'saved'
}

function reset() {
  state.value = 'idle'
  progress.value = 0
  extracted.value = null
  touched.value = { title: false, vendor: false, amount: false }
}

onMounted(() => {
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
  <div class="scanner-page" ref="pageRef">
    <PageHeader title="AI Receipt Scanner" sub="Extract and review expense details before saving." />

    <section class="scanner-hero" data-reveal>
      <div>
        <span class="scanner-pill">
          <IconSymbol name="receipt" :size="16" />
          Treasurer capture
        </span>
        <h2>Receipt to expense in review-first steps</h2>
        <p>Upload or capture, let the simulated AI extract fields, then verify the values before adding to expenses.</p>
      </div>
      <div class="scanner-stat">
        <span>AI category</span>
        <strong>{{ extracted?.category || 'Pending scan' }}</strong>
        <small>Always editable before save</small>
      </div>
    </section>

    <section v-if="state === 'idle'" class="drop-zone" data-reveal>
      <div class="drop-icon">
        <IconSymbol name="camera" :size="42" />
      </div>
      <h3>Upload or capture receipt</h3>
      <p>JPG, PNG, or PDF. The scanner extracts vendor, amount, category, and date for treasurer review.</p>
      <div class="drop-actions">
        <button class="btn btn-primary" type="button" @click="scan">
          <IconSymbol name="camera" :size="17" />
          Select receipt
        </button>
        <button class="btn btn-ghost" type="button" @click="scan">
          <IconSymbol name="receiptDoc" :size="17" />
          Use sample receipt
        </button>
      </div>
    </section>

    <section v-else-if="state === 'scanning'" class="scan-state card" data-reveal role="status">
      <div class="scan-icon">
        <IconSymbol name="receiptDoc" :size="46" />
      </div>
      <h3>Scanning receipt</h3>
      <p>Extracting vendor, amount, category, and date from the receipt image.</p>
      <div
        class="progress"
        role="progressbar"
        aria-label="Receipt scan progress"
        :aria-valuemin="0"
        :aria-valuemax="100"
        :aria-valuenow="progress"
      >
        <span :style="{ width: `${progress}%` }"></span>
      </div>
    </section>

    <section v-else-if="state === 'review'" class="card review-card" data-reveal>
      <div class="review-head">
        <span class="badge badge-info">
          <IconSymbol name="assistant" :size="13" />
          Extracted by simulated AI
        </span>
        <span class="confidence">Confidence: 92%</span>
      </div>

      <label class="field" for="receipt-title">
        <span>Title</span>
        <input id="receipt-title" class="input" v-model="extracted.title" :aria-invalid="!!formErrors.title" @blur="touched.title = true" />
      </label>
      <p v-if="formErrors.title" class="field-error">{{ formErrors.title }}</p>

      <div class="form-grid">
        <label class="field" for="receipt-vendor">
          <span>Vendor</span>
          <input id="receipt-vendor" class="input" v-model="extracted.vendor" :aria-invalid="!!formErrors.vendor" @blur="touched.vendor = true" />
        </label>
        <label class="field" for="receipt-amount">
          <span>Amount</span>
          <input id="receipt-amount" class="input" type="number" v-model="extracted.amount" :aria-invalid="!!formErrors.amount" @blur="touched.amount = true" />
        </label>
      </div>
      <p v-if="formErrors.vendor" class="field-error">{{ formErrors.vendor }}</p>
      <p v-if="formErrors.amount" class="field-error">{{ formErrors.amount }}</p>

      <div class="form-grid">
        <label class="field" for="receipt-category">
          <span>Category</span>
          <select id="receipt-category" class="select" v-model="extracted.category">
            <option>Maintenance</option>
            <option>Salaries</option>
            <option>Utilities</option>
            <option>Repairs</option>
            <option>Events</option>
          </select>
        </label>
        <label class="field" for="receipt-date">
          <span>Date</span>
          <input id="receipt-date" class="input" type="date" v-model="extracted.date" />
        </label>
      </div>

      <div class="review-actions">
        <button class="btn btn-ghost" type="button" @click="reset">Rescan</button>
        <button class="btn btn-primary" type="button" @click="save">
          Confirm and save
        </button>
      </div>
    </section>

    <section v-else class="saved-state card" data-reveal role="status">
      <div class="saved-icon">
        <IconSymbol name="success" :size="44" />
      </div>
      <h3>Expense recorded</h3>
      <p>{{ extracted.title }} from {{ extracted.vendor }} was saved for {{ inr(extracted.amount) }}.</p>
      <div class="saved-actions">
        <button class="btn" type="button" @click="reset">Scan another</button>
        <button class="btn btn-primary" type="button" @click="router.push('/expenses')">View expenses</button>
      </div>
    </section>
  </div>
</template>

<style scoped>
.scanner-page {
  display: grid;
  gap: 16px;
}

.scanner-hero {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.scanner-pill,
.drop-actions,
.review-head,
.review-actions,
.saved-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.scanner-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.scanner-hero h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.scanner-hero p,
.scanner-stat span,
.scanner-stat small,
.drop-zone p,
.scan-state p,
.saved-state p,
.confidence {
  margin: 0;
  color: var(--c-text-soft);
}

.scanner-hero p {
  margin-top: 6px;
  max-width: 62ch;
}

.scanner-stat {
  min-height: 92px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.scanner-stat span,
.scanner-stat small,
.confidence {
  font-size: 0.84rem;
}

.scanner-stat strong {
  display: block;
  margin-top: 12px;
  font-size: 1.15rem;
}

.drop-zone,
.scan-state,
.saved-state {
  display: grid;
  place-items: center;
  gap: 12px;
  text-align: center;
  padding: 38px 20px;
}

.drop-zone {
  border: 2px dashed var(--c-border);
  border-radius: 16px;
  background: var(--c-surface);
}

.drop-zone:hover {
  border-color: var(--c-primary);
}

.drop-icon,
.scan-icon,
.saved-icon {
  width: 70px;
  height: 70px;
  display: grid;
  place-items: center;
  border-radius: 18px;
  background: var(--c-primary-soft);
  color: var(--c-primary);
}

.scan-icon {
  animation: pulse 1.1s infinite;
}

.saved-icon {
  background: var(--c-success-soft);
  color: var(--c-success);
}

.scan-state .progress {
  width: min(420px, 100%);
}

.review-card {
  display: grid;
  gap: 10px;
}

.review-head {
  justify-content: space-between;
  flex-wrap: wrap;
}

.form-grid {
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
}

.field > span {
  display: block;
  margin-bottom: 6px;
  color: var(--c-text-soft);
  font-size: 0.82rem;
  font-weight: 700;
}

.field-error {
  margin: -8px 0 4px;
  color: var(--c-danger);
  font-size: 0.82rem;
  font-weight: 700;
}

.review-actions,
.saved-actions {
  justify-content: flex-end;
  flex-wrap: wrap;
}

@keyframes pulse {
  0%, 100% { opacity: 0.55; transform: scale(0.97); }
  50% { opacity: 1; transform: scale(1.03); }
}

@media (min-width: 760px) {
  .scanner-hero {
    grid-template-columns: 1fr 260px;
    align-items: center;
  }
}

@media (prefers-reduced-motion: reduce) {
  .scan-icon {
    animation: none;
  }
}

@media (max-width: 540px) {
  .drop-actions,
  .review-actions,
  .saved-actions {
    display: grid;
    width: 100%;
  }
}
</style>
