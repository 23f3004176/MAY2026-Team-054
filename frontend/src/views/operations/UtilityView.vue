<script setup>
import { ref } from 'vue'
import { useDataStore } from '@/stores/data'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const editing = ref({})

function consumption(m) { return Math.max(0, m.curr - m.prev) }
function save(m) {
  if (editing.value[m.id] != null) data.updateMeter(m.id, Number(editing.value[m.id]))
  delete editing.value[m.id]
}
</script>

<template>
  <div>
    <PageHeader title="Utility Meters" sub="Record monthly water & electricity readings" />

    <div class="grid grid-2 mb-16">
      <div v-for="m in data.meters" :key="m.id" class="card">
        <div class="row-between">
          <strong>{{ m.block }}</strong>
          <span class="badge badge-muted">{{ m.month }}</span>
        </div>
        <div class="readings mt-16">
          <div><div class="faint" style="font-size:0.72rem">PREVIOUS</div><div style="font-weight:700">{{ m.prev }}</div></div>
          <IconSymbol name="chevron" :size="18" class="reading-arrow" />
          <div>
            <div class="faint" style="font-size:0.72rem">CURRENT</div>
            <input v-if="editing[m.id] != null" class="input" style="width:90px;padding:6px" type="number" v-model="editing[m.id]" />
            <div v-else style="font-weight:700">{{ m.curr }}</div>
          </div>
        </div>
        <div class="row-between mt-16">
          <span class="badge badge-info">Used: {{ consumption(m) }} {{ m.unit }}</span>
          <button v-if="editing[m.id] != null" class="btn btn-sm btn-primary" @click="save(m)">Save</button>
          <button v-else class="btn btn-sm" @click="editing[m.id] = m.curr">Update reading</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.readings { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.reading-arrow { color: var(--c-text-faint); }
</style>
