<script setup>
import { ref } from 'vue'
import { useDataStore } from '@/stores/data'
import { inr } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const payingId = ref(null)
const method = ref('UPI')
const done = ref(false)

function pay() {
  data.payDue(payingId.value, method.value)
  done.value = true
  setTimeout(() => { done.value = false; payingId.value = null }, 1400)
}
</script>

<template>
  <div>
    <PageHeader title="Maintenance Bills" sub="Pay your dues online — no office visit needed" />

    <div class="card card-pad-0 mb-16">
      <div style="padding:16px 16px 8px" class="card-title">Bills</div>
      <ul class="list">
        <li v-for="d in data.dues" :key="d.id" class="list-row">
          <span class="icon-circle">
            <IconSymbol :name="d.status === 'paid' ? 'success' : 'payment'" :size="21" />
          </span>
          <div class="grow">
            <div style="font-weight:600">Maintenance — {{ d.month }}</div>
            <div class="faint" style="font-size:0.78rem">
              <template v-if="d.status === 'paid'">Paid {{ d.paidOn }} via {{ d.method }}</template>
              <template v-else>Due by {{ d.dueDate }}</template>
            </div>
          </div>
          <div style="text-align:right">
            <strong>{{ inr(d.amount) }}</strong><br>
            <button v-if="d.status === 'pending'" class="btn btn-primary btn-sm mt-8" @click="payingId = d.id">Pay now</button>
            <span v-else class="badge badge-success">Paid</span>
          </div>
        </li>
      </ul>
    </div>

    <div class="card">
      <div class="card-title mb-8">Payment summary</div>
      <div class="row-between"><span class="muted">Total pending</span><strong>{{ inr(data.pendingDuesTotal) }}</strong></div>
    </div>

    <AppModal v-if="payingId" :title="done ? 'Payment successful' : 'Pay maintenance'" @close="payingId = null">
      <div v-if="done" class="center" style="padding:20px 0">
        <div class="success-icon"><IconSymbol name="success" :size="46" /></div>
        <p style="font-weight:700">Payment received</p>
        <p class="muted">A receipt has been sent to your email.</p>
      </div>
      <template v-else>
        <p class="muted mb-16">Choose a payment method to complete your maintenance payment.</p>
        <div class="grid grid-2 mb-16">
          <button v-for="m in ['UPI', 'Card', 'Net Banking', 'Wallet']" :key="m"
            class="pm" :class="{ active: method === m }" @click="method = m">{{ m }}</button>
        </div>
        <button class="btn btn-primary btn-block" @click="pay">Confirm payment</button>
      </template>
    </AppModal>
  </div>
</template>

<style scoped>
.pm { padding: 14px; border: 1px solid var(--c-border); border-radius: 12px; background: #fff; font-weight: 600; }
.pm.active { border-color: var(--c-primary); background: var(--c-primary-soft); color: var(--c-primary); }
.success-icon { width: 64px; height: 64px; display: grid; place-items: center; margin: 0 auto 10px; border-radius: 18px; color: var(--c-success); background: var(--c-success-soft); }
</style>
