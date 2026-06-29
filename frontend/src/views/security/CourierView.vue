<script setup>
import { ref } from 'vue'
import { useDataStore } from '@/stores/data'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const showAdd = ref(false)
const form = ref({ company: '', flat: '' })

function add() {
  if (!form.value.company || !form.value.flat) return
  data.addCourier({ ...form.value })
  form.value = { company: '', flat: '' }
  showAdd.value = false
}
</script>

<template>
  <div>
    <PageHeader title="Courier & Deliveries" sub="Log packages — residents get notified instantly">
      <template #actions><button class="btn btn-primary" @click="showAdd = true">+ Log courier</button></template>
    </PageHeader>

    <div class="card card-pad-0">
      <ul class="list">
        <li v-for="c in data.couriers" :key="c.id" class="list-row">
          <span class="icon-circle"><IconSymbol :name="c.status === 'collected' ? 'courierDone' : 'courier'" :size="21" /></span>
          <div class="grow">
            <div style="font-weight:600">{{ c.company }}</div>
            <div class="faint" style="font-size:0.78rem">Flat {{ c.flat }} · {{ c.time }}</div>
          </div>
          <div style="text-align:right">
            <span class="badge" :class="c.status === 'collected' ? 'badge-success' : 'badge-warn'">
              {{ c.status === 'collected' ? 'Collected' : 'At gate' }}
            </span>
            <div class="mt-8">
              <button v-if="c.status === 'at-gate'" class="btn btn-sm btn-success" @click="data.collectCourier(c.id)">Mark collected</button>
            </div>
          </div>
        </li>
      </ul>
    </div>

    <AppModal v-if="showAdd" title="Log a courier delivery" @close="showAdd = false">
      <div class="field"><label>Courier / company</label><input class="input" v-model="form.company" placeholder="e.g. Amazon, Blue Dart" /></div>
      <div class="field"><label>Flat</label><input class="input" v-model="form.flat" placeholder="e.g. A-0902" /></div>
      <p class="muted mb-16" style="font-size:0.84rem">The resident will be notified to collect the package.</p>
      <button class="btn btn-primary btn-block" @click="add">Log & notify resident</button>
    </AppModal>
  </div>
</template>
