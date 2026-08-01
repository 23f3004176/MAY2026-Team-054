<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { inr } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const pageRef = ref(null)
const payingId = ref(null)
const method = ref('UPI')
const paymentState = ref('idle')
const receiptCode = ref('')
const activeTab = ref('pending')

const pendingBills = computed(() => data.dues.filter((due) => due.status === 'pending'))
const paidBills = computed(() => data.dues.filter((due) => due.status === 'paid'))
const visibleBills = computed(() => activeTab.value === 'pending' ? pendingBills.value : paidBills.value)
const selectedDue = computed(() => data.dues.find((due) => due.id === payingId.value))
const totalPaid = computed(() => paidBills.value.reduce((sum, due) => sum + due.amount, 0))

const methods = [
  { key: 'UPI', icon: 'payment', detail: 'Fastest for monthly dues' },
  { key: 'Card', icon: 'credit', detail: 'Credit or debit card' },
  { key: 'Net Banking', icon: 'bank', detail: 'Bank transfer simulation' },
  { key: 'Cash', icon: 'cash', detail: 'Record offline payment' },
]

function openPayment(id) {
  payingId.value = id
  method.value = 'UPI'
  paymentState.value = 'idle'
  receiptCode.value = ''
}

async function pay() {
  if (!selectedDue.value || paymentState.value === 'processing') return

  paymentState.value = 'processing'
  try {
    const paidMonth = selectedDue.value.month
    await data.payDue(payingId.value, method.value)
    receiptCode.value = `GVH-${paidMonth.replace(/\s+/g, '').toUpperCase()}-${method.value.replace(/\s+/g, '')}`
    paymentState.value = 'done'
  } catch (error) {
    data.setError('finance', error)
    paymentState.value = 'idle'
  }
}

function closeModal() {
  payingId.value = null
  paymentState.value = 'idle'
}

onMounted(() => {
  data.loadFinance().catch(() => {})

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

  gsap.from(pageRef.value?.querySelectorAll('[data-reveal]') || [], {
    y: 10,
    opacity: 0,
    duration: 0.22,
    ease: 'power2.out',
    stagger: 0.035,
  })
})
</script>

<template>
  <div class="payment-page" ref="pageRef">
    <PageHeader title="Maintenance Bills" sub="Pay pending dues and keep receipts ready for society records." />

    <div v-if="data.errors.finance" class="notice-strip" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.finance }}
    </div>

    <section class="payment-hero" data-reveal>
      <div>
        <span class="payment-pill">
          <IconSymbol name="payment" :size="16" />
          Resident billing
        </span>
        <h2>{{ pendingBills.length ? `${inr(data.pendingDuesTotal)} pending` : 'All dues are clear' }}</h2>
        <p>
          Settle monthly dues in a few taps and keep every receipt ready for society records.
        </p>
      </div>

      <div class="payment-summary">
        <div>
          <span>Total paid</span>
          <strong>{{ inr(totalPaid) }}</strong>
        </div>
        <div>
          <span>Pending bills</span>
          <strong>{{ pendingBills.length }}</strong>
        </div>
      </div>
    </section>

    <section class="bill-tabs" data-reveal aria-label="Bill status filter">
      <button type="button" class="tab" :class="{ active: activeTab === 'pending' }" @click="activeTab = 'pending'">
        Pending
        <span>{{ pendingBills.length }}</span>
      </button>
      <button type="button" class="tab" :class="{ active: activeTab === 'paid' }" @click="activeTab = 'paid'">
        Paid
        <span>{{ paidBills.length }}</span>
      </button>
    </section>

    <section class="card card-pad-0" data-reveal>
      <div class="bill-head">
        <div>
          <h3>{{ activeTab === 'pending' ? 'Pending maintenance' : 'Paid maintenance' }}</h3>
          <p>{{ activeTab === 'pending' ? 'Complete payment and receive a receipt reference.' : 'Receipts stay ready for export and sharing.' }}</p>
        </div>
      </div>

      <ul v-if="visibleBills.length" class="list">
        <li v-for="bill in visibleBills" :key="bill.id" class="list-row bill-row">
          <span class="icon-circle" :class="{ paid: bill.status === 'paid' }">
            <IconSymbol :name="bill.status === 'paid' ? 'success' : 'payment'" :size="21" />
          </span>
          <div class="grow bill-copy">
            <div class="bill-title">Maintenance — {{ bill.month }}</div>
            <div class="bill-sub">
              <template v-if="bill.status === 'paid'">
                Paid {{ bill.paidOn }} via {{ bill.method }}
              </template>
              <template v-else>
                Due by {{ bill.dueDate }}
              </template>
            </div>
          </div>
          <div class="bill-actions">
            <strong>{{ inr(bill.amount) }}</strong>
            <button
              v-if="bill.status === 'pending'"
              class="btn btn-primary btn-sm"
              type="button"
              @click="openPayment(bill.id)"
            >
              Pay now
            </button>
            <button v-else class="btn btn-ghost btn-sm" type="button">
              <IconSymbol name="download" :size="15" />
              Receipt
            </button>
          </div>
        </li>
      </ul>

      <div v-else class="empty-state">
        <IconSymbol name="success" :size="28" />
        <strong>No {{ activeTab }} bills</strong>
        <span>{{ activeTab === 'pending' ? 'You have no pending maintenance dues.' : 'Paid bills will appear here after payment.' }}</span>
      </div>
    </section>

    <section class="card receipt-panel" data-reveal>
      <div>
        <h3>Receipt center</h3>
        <p>Paid maintenance receipts are grouped here for records, export, and resident follow-up.</p>
      </div>
      <button class="btn btn-ghost" type="button" :disabled="!paidBills.length">
        <IconSymbol name="download" :size="16" />
        Export paid receipts
      </button>
    </section>

    <AppModal v-if="payingId" :title="paymentState === 'done' ? 'Payment successful' : 'Pay maintenance'" @close="closeModal">
      <div v-if="paymentState === 'done'" class="payment-success" role="status">
        <span><IconSymbol name="success" :size="42" /></span>
        <strong>Payment received</strong>
        <p>{{ selectedDue?.month || 'Maintenance' }} is marked as paid via {{ method }}.</p>
        <div class="receipt-code">
          <small>Receipt reference</small>
          <b>{{ receiptCode }}</b>
        </div>
        <button class="btn btn-primary btn-block" type="button" @click="closeModal">
          Done
        </button>
      </div>

      <template v-else>
        <div class="payment-modal-summary">
          <span>
            <strong>{{ selectedDue?.month }}</strong>
            <small>Due {{ selectedDue?.dueDate }}</small>
          </span>
          <b>{{ inr(selectedDue?.amount || 0) }}</b>
        </div>

        <div class="method-grid" aria-label="Payment method">
          <button
            v-for="item in methods"
            :key="item.key"
            type="button"
            class="method-card"
            :class="{ active: method === item.key }"
            :aria-pressed="method === item.key"
            @click="method = item.key"
          >
            <IconSymbol :name="item.icon" :size="19" />
            <span>
              <strong>{{ item.key }}</strong>
              <small>{{ item.detail }}</small>
            </span>
          </button>
        </div>

        <button class="btn btn-primary btn-block" type="button" :disabled="paymentState === 'processing'" @click="pay">
          <IconSymbol :name="paymentState === 'processing' ? 'ellipsis' : 'payment'" :size="17" />
          {{ paymentState === 'processing' ? 'Confirming payment...' : `Confirm ${method} payment` }}
        </button>
      </template>
    </AppModal>
  </div>
</template>

<style scoped>
.payment-page {
  display: grid;
  gap: 16px;
}

.payment-hero {
  display: grid;
  gap: 16px;
  border-radius: 16px;
  padding: 18px;
  background:
    radial-gradient(circle at 100% 0%, color-mix(in oklch, var(--c-accent-soft), white 20%) 0, transparent 32%),
    linear-gradient(135deg, var(--c-primary-soft), #fff 68%);
}

.payment-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.payment-hero h2 {
  max-width: 720px;
  margin-top: 12px;
  font-size: 1.65rem;
  letter-spacing: 0;
}

.payment-hero p {
  max-width: 680px;
  margin: 8px 0 0;
  color: var(--c-text-soft);
}

.payment-summary {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.payment-summary div {
  display: grid;
  gap: 2px;
  border-radius: 14px;
  padding: 12px;
  background: rgba(255,255,255,0.76);
}

.payment-summary span,
.bill-sub,
.receipt-panel p,
.payment-modal-summary small,
.method-card small {
  color: var(--c-text-soft);
  font-size: 0.8rem;
}

.payment-summary strong {
  font-size: 1.2rem;
  font-variant-numeric: tabular-nums;
}

.bill-tabs {
  display: flex;
  gap: 8px;
  overflow-x: auto;
}

.bill-tabs .tab {
  display: inline-flex;
  align-items: center;
  gap: 7px;
}

.bill-tabs .tab span {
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

.bill-tabs .tab.active span {
  color: var(--c-primary);
  background: #fff;
}

.bill-head {
  padding: 16px 16px 8px;
}

.bill-head h3,
.receipt-panel h3 {
  font-size: 1rem;
}

.bill-head p {
  margin: 3px 0 0;
  color: var(--c-text-soft);
  font-size: 0.86rem;
}

.bill-row {
  align-items: flex-start;
}

.icon-circle.paid {
  color: var(--c-success);
  background: var(--c-success-soft);
}

.bill-copy {
  min-width: 0;
}

.bill-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-weight: 800;
}

.bill-actions {
  display: grid;
  justify-items: end;
  gap: 8px;
  min-width: 108px;
  text-align: right;
  font-variant-numeric: tabular-nums;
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
  color: var(--c-success);
}

.receipt-panel {
  display: grid;
  gap: 14px;
}

.receipt-panel p {
  margin: 4px 0 0;
}

.payment-modal-summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  border-radius: 14px;
  padding: 12px;
  margin-bottom: 14px;
  background: var(--c-surface-muted);
}

.payment-modal-summary strong,
.payment-modal-summary small {
  display: block;
}

.payment-modal-summary b {
  font-variant-numeric: tabular-nums;
}

.method-grid {
  display: grid;
  gap: 10px;
  margin-bottom: 16px;
}

.method-card {
  display: grid;
  grid-template-columns: 38px minmax(0, 1fr);
  gap: 10px;
  align-items: center;
  border: 1px solid var(--c-border);
  border-radius: 14px;
  padding: 11px;
  color: var(--c-text);
  background: #fff;
  text-align: left;
  transition: background .18s ease, border-color .18s ease, transform .12s ease;
}

.method-card:hover,
.method-card.active {
  border-color: color-mix(in oklch, var(--c-primary), white 30%);
  background: var(--c-primary-soft);
}

.method-card:active {
  transform: scale(0.99);
}

.method-card > svg {
  color: var(--c-primary);
}

.method-card strong,
.method-card small {
  display: block;
}

.payment-success {
  display: grid;
  justify-items: center;
  gap: 10px;
  padding: 16px 0 4px;
  text-align: center;
}

.payment-success > span {
  display: grid;
  place-items: center;
  width: 66px;
  height: 66px;
  border-radius: 16px;
  color: var(--c-success);
  background: var(--c-success-soft);
}

.payment-success p {
  max-width: 38ch;
  margin: 0;
  color: var(--c-text-soft);
}

.receipt-code {
  display: grid;
  gap: 2px;
  width: 100%;
  border-radius: 14px;
  padding: 12px;
  background: var(--c-surface-muted);
}

.receipt-code small {
  color: var(--c-text-soft);
}

@media (max-width: 560px) {
  .bill-row {
    flex-wrap: wrap;
  }

  .bill-actions {
    width: 100%;
    justify-items: start;
    padding-left: 54px;
    text-align: left;
  }
}

@media (min-width: 720px) {
  .payment-hero {
    grid-template-columns: minmax(0, 1fr) minmax(260px, 0.34fr);
    padding: 22px;
  }

  .payment-hero h2 {
    font-size: 2rem;
  }

  .receipt-panel {
    grid-template-columns: minmax(0, 1fr) auto;
    align-items: center;
  }
}

@media (prefers-reduced-motion: reduce) {
  .method-card {
    transition: none;
  }
}
</style>
