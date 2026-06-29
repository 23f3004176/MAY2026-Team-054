<script setup>
import { ref } from 'vue'
import { useDataStore } from '@/stores/data'
import { useRouter } from 'vue-router'
import { inr } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const router = useRouter()
const state = ref('idle') // idle | scanning | review | saved
const extracted = ref(null)

// simulated OCR results pool
const samples = [
  { title: 'Generator diesel refill', vendor: 'IndianOil', amount: 12400, category: 'Utilities', date: '2026-06-30' },
  { title: 'Garden plants & manure', vendor: 'GreenThumb', amount: 5600, category: 'Maintenance', date: '2026-06-30' },
  { title: 'CCTV camera replacement', vendor: 'SecureForce', amount: 9800, category: 'Repairs', date: '2026-06-30' },
]

function scan() {
  state.value = 'scanning'
  setTimeout(() => {
    extracted.value = { ...samples[data.expenses.length % samples.length] }
    state.value = 'review'
  }, 1500)
}
function save() {
  data.addExpense({ ...extracted.value, amount: Number(extracted.value.amount), aiCategorized: true })
  state.value = 'saved'
}
</script>

<template>
  <div>
    <PageHeader title="AI Receipt Scanner" sub="Upload a receipt — we extract the details automatically" />

    <div v-if="state === 'idle'" class="card drop" @click="scan">
      <div class="drop-ico"><IconSymbol name="camera" :size="42" /></div>
      <strong>Tap to upload or capture a receipt</strong>
      <p class="muted" style="font-size:0.86rem">JPG, PNG or PDF · AI extracts vendor, amount & category</p>
      <button class="btn btn-primary mt-16">Select receipt</button>
    </div>

    <div v-else-if="state === 'scanning'" class="card center" style="padding:40px">
      <div class="scanner"><IconSymbol name="receiptDoc" :size="48" /></div>
      <p class="mt-16" style="font-weight:600">Scanning receipt…</p>
      <p class="muted" style="font-size:0.84rem">Extracting vendor, amount and category</p>
    </div>

    <div v-else-if="state === 'review'" class="card">
      <div class="badge badge-info mb-16"><IconSymbol name="assistant" :size="13" /> Extracted by AI — please verify</div>
      <div class="field"><label>Title</label><input class="input" v-model="extracted.title" /></div>
      <div class="grid grid-2">
        <div class="field"><label>Vendor</label><input class="input" v-model="extracted.vendor" /></div>
        <div class="field"><label>Amount (₹)</label><input class="input" type="number" v-model="extracted.amount" /></div>
      </div>
      <div class="grid grid-2">
        <div class="field"><label>Category</label>
          <select class="select" v-model="extracted.category"><option>Maintenance</option><option>Salaries</option><option>Utilities</option><option>Repairs</option><option>Events</option></select>
        </div>
        <div class="field"><label>Date</label><input class="input" type="date" v-model="extracted.date" /></div>
      </div>
      <div class="row" style="gap:8px">
        <button class="btn btn-ghost grow" @click="state = 'idle'">Rescan</button>
        <button class="btn btn-primary grow" @click="save">Confirm & save</button>
      </div>
    </div>

    <div v-else class="card center" style="padding:36px">
      <div class="saved-icon"><IconSymbol name="success" :size="46" /></div>
      <p style="font-weight:700">Expense recorded</p>
      <p class="muted">{{ extracted.title }} — {{ inr(extracted.amount) }}</p>
      <div class="row mt-16" style="gap:8px;justify-content:center">
        <button class="btn" @click="state = 'idle'">Scan another</button>
        <button class="btn btn-primary" @click="router.push('/expenses')">View expenses</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.drop { text-align: center; padding: 40px 20px; border: 2px dashed var(--c-border); cursor: pointer; }
.drop:hover { border-color: var(--c-primary); background: var(--c-primary-soft); }
.drop-ico { width: 68px; height: 68px; display: grid; place-items: center; margin: 0 auto 12px; border-radius: 18px; color: var(--c-primary); background: var(--c-primary-soft); }
.scanner { color: var(--c-primary); display: inline-block; animation: pulse 1.2s infinite; }
.saved-icon { width: 64px; height: 64px; display: grid; place-items: center; margin: 0 auto 10px; border-radius: 18px; color: var(--c-success); background: var(--c-success-soft); }
@keyframes pulse { 0%,100% { opacity: .4; transform: scale(.95); } 50% { opacity: 1; transform: scale(1.05); } }
</style>
