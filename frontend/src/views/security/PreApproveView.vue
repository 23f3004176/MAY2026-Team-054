<script setup>
import { ref } from 'vue'
import { useDataStore } from '@/stores/data'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const showAdd = ref(false)
const form = ref({ name: '', purpose: 'Personal', validUntil: '', recurring: false })

function add() {
  if (!form.value.name) return
  data.addPreApproval({ ...form.value })
  form.value = { name: '', purpose: 'Personal', validUntil: '', recurring: false }
  showAdd.value = false
}
</script>

<template>
  <div>
    <PageHeader title="My Visitors" sub="Pre-approve guests for quick, secure entry">
      <template #actions><button class="btn btn-primary" @click="showAdd = true">+ Pre-approve</button></template>
    </PageHeader>

    <div class="grid grid-2 mb-16">
      <div v-for="p in data.preApprovals" :key="p.id" class="card pass">
        <div class="row-between">
          <strong>{{ p.name }}</strong>
          <span v-if="p.recurring" class="badge badge-info">Recurring</span>
        </div>
        <div class="muted" style="font-size:0.84rem">{{ p.purpose }}</div>
        <div class="code">{{ p.code }}</div>
        <div class="faint" style="font-size:0.76rem">Valid until {{ p.validUntil || 'today' }}</div>
      </div>
    </div>

    <div v-if="!data.preApprovals.length" class="empty"><IconSymbol name="visitorApproved" :size="40" />No pre-approved visitors yet.</div>

    <AppModal v-if="showAdd" title="Pre-approve a visitor" @close="showAdd = false">
      <div class="field"><label>Visitor / group name</label><input class="input" v-model="form.name" placeholder="e.g. House help, Guests" /></div>
      <div class="field"><label>Purpose</label>
        <select class="select" v-model="form.purpose"><option>Personal</option><option>Daily help</option><option>Service</option><option>Delivery</option></select>
      </div>
      <div class="field"><label>Valid until</label><input class="input" type="date" v-model="form.validUntil" /></div>
      <label class="row" style="gap:8px;margin-bottom:16px"><input type="checkbox" v-model="form.recurring" /> Recurring entry (e.g. daily staff)</label>
      <button class="btn btn-primary btn-block" @click="add">Generate entry pass</button>
    </AppModal>
  </div>
</template>

<style scoped>
.pass { background: linear-gradient(135deg, #eef2ff, #fff); }
.code { font-family: monospace; font-size: 1.3rem; font-weight: 800; letter-spacing: .1em; color: var(--c-primary); margin: 10px 0 4px; }
</style>
