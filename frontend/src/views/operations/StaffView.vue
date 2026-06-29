<script setup>
import { ref, computed } from 'vue'
import { useDataStore } from '@/stores/data'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const showAdd = ref(false)
const form = ref({ name: '', role: 'Housekeeping', shift: 'Morning', phone: '' })
const presentCount = computed(() => data.staff.filter((s) => s.present).length)
const roleIcon = { Security: 'guard', Gardener: 'leaf', Electrician: 'utility', Housekeeping: 'cleaning', Plumber: 'maintenance' }

function add() {
  if (!form.value.name) return
  data.addStaff({ ...form.value })
  form.value = { name: '', role: 'Housekeeping', shift: 'Morning', phone: '' }
  showAdd.value = false
}
</script>

<template>
  <div>
    <PageHeader title="Staff Management" :sub="`${presentCount}/${data.staff.length} present today`">
      <template #actions><button class="btn btn-primary" @click="showAdd = true">+ Add staff</button></template>
    </PageHeader>

    <div class="card card-pad-0">
      <ul class="list">
        <li v-for="s in data.staff" :key="s.id" class="list-row">
          <span class="icon-circle"><IconSymbol :name="roleIcon[s.role] || 'staff'" :size="21" /></span>
          <div class="grow">
            <div style="font-weight:600">{{ s.name }}</div>
            <div class="faint" style="font-size:0.78rem">{{ s.role }} · {{ s.shift }} · {{ s.phone }}</div>
          </div>
          <button class="btn btn-sm" :class="s.present ? 'btn-success' : 'btn-ghost'" @click="data.toggleStaffPresent(s.id)">
            {{ s.present ? '✓ Present' : 'Absent' }}
          </button>
        </li>
      </ul>
    </div>

    <AppModal v-if="showAdd" title="Add staff member" @close="showAdd = false">
      <div class="field"><label>Name</label><input class="input" v-model="form.name" /></div>
      <div class="field"><label>Role</label>
        <select class="select" v-model="form.role"><option>Housekeeping</option><option>Gardener</option><option>Security</option><option>Electrician</option><option>Plumber</option></select>
      </div>
      <div class="field"><label>Shift</label>
        <select class="select" v-model="form.shift"><option>Morning</option><option>Day</option><option>Night</option><option>On-call</option></select>
      </div>
      <div class="field"><label>Phone</label><input class="input" v-model="form.phone" /></div>
      <button class="btn btn-primary btn-block" @click="add">Add to roster</button>
    </AppModal>
  </div>
</template>
