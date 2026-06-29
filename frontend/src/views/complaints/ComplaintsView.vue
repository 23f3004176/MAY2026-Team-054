<script setup>
import { ref, computed } from 'vue'
import { useDataStore } from '@/stores/data'
import { useAuthStore } from '@/stores/auth'
import { ROLES } from '@/config/roles'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const auth = useAuthStore()
const isResident = computed(() => auth.role === ROLES.RESIDENT)
const canResolve = computed(() => auth.role === ROLES.SECRETARY)

const showRaise = ref(false)
const manageTarget = ref(null)
const filter = ref('all')

const form = ref({ title: '', category: 'Plumbing', priority: 'medium' })
const edit = ref({ status: 'open', remarks: '', assignee: '' })

const statusBadge = { open: 'badge-warn', 'in-progress': 'badge-info', resolved: 'badge-success' }

const list = computed(() => {
  let l = isResident.value ? data.complaints.filter((c) => c.flat === auth.profile.flat) : data.complaints
  if (filter.value !== 'all') l = l.filter((c) => c.status === filter.value)
  return l
})

function raise() {
  if (!form.value.title) return
  data.addComplaint({ ...form.value, flat: auth.profile.flat })
  form.value = { title: '', category: 'Plumbing', priority: 'medium' }
  showRaise.value = false
}
function openManage(c) {
  manageTarget.value = c
  edit.value = { status: c.status, remarks: c.remarks, assignee: c.assignee || '' }
}
function saveManage() {
  data.updateComplaint(manageTarget.value.id, { ...edit.value })
  manageTarget.value = null
}
</script>

<template>
  <div>
    <PageHeader title="Complaints" :sub="isResident ? 'Raise and track your complaints' : 'Review and resolve resident complaints'">
      <template #actions>
        <button v-if="isResident" class="btn btn-primary" @click="showRaise = true">+ Raise complaint</button>
      </template>
    </PageHeader>

    <div class="tabs mb-16">
      <button v-for="f in ['all', 'open', 'in-progress', 'resolved']" :key="f" class="tab" :class="{ active: filter === f }" @click="filter = f">{{ f }}</button>
    </div>

    <div class="list">
      <div v-for="c in list" :key="c.id" class="card mb-8">
        <div class="row-between">
          <strong>{{ c.title }}</strong>
          <span class="badge" :class="statusBadge[c.status]">{{ c.status }}</span>
        </div>
        <div class="faint mt-8" style="font-size:0.78rem">
          {{ c.category }} · Flat {{ c.flat }} · {{ c.created }}
          <span class="badge badge-muted" style="margin-left:4px">{{ c.priority }} priority</span>
          <span v-if="c.aiRouted" class="badge badge-info" style="margin-left:4px"><IconSymbol name="assistant" :size="13" /> Auto-routed</span>
        </div>
        <div v-if="c.assignee" class="row mt-8 assign-row"><IconSymbol name="assigned" :size="15" /> Assigned: <strong>{{ c.assignee }}</strong></div>
        <div v-if="c.remarks" class="remark mt-8"><IconSymbol name="message" :size="15" /> {{ c.remarks }}</div>
        <div v-if="canResolve" class="mt-16">
          <button class="btn btn-sm" @click="openManage(c)">Update status</button>
        </div>
      </div>
      <div v-if="!list.length" class="empty"><IconSymbol name="complaint" :size="40" />No complaints here.</div>
    </div>

    <!-- Raise (resident) -->
    <AppModal v-if="showRaise" title="Raise a complaint" @close="showRaise = false">
      <div class="field"><label>What's the issue?</label><input class="input" v-model="form.title" placeholder="Describe briefly" /></div>
      <div class="field"><label>Category</label>
        <select class="select" v-model="form.category"><option v-for="c in data.complaintCategories" :key="c">{{ c }}</option></select>
      </div>
      <div class="field"><label>Priority</label>
        <select class="select" v-model="form.priority"><option>low</option><option>medium</option><option>high</option></select>
      </div>
      <p class="muted mb-16 ai-note"><IconSymbol name="assistant" :size="15" /> AI will auto-classify and route your complaint to the right vendor.</p>
      <button class="btn btn-primary btn-block" @click="raise">Submit complaint</button>
    </AppModal>

    <!-- Manage (secretary) -->
    <AppModal v-if="manageTarget" title="Update complaint" @close="manageTarget = null">
      <p class="mb-16"><strong>{{ manageTarget.title }}</strong></p>
      <div class="field"><label>Status</label>
        <select class="select" v-model="edit.status"><option>open</option><option>in-progress</option><option>resolved</option></select>
      </div>
      <div class="field"><label>Assign to vendor</label><input class="input" v-model="edit.assignee" placeholder="Vendor / staff" /></div>
      <div class="field"><label>Remarks (visible to resident)</label><textarea class="textarea" v-model="edit.remarks" placeholder="Progress update..."></textarea></div>
      <button class="btn btn-primary btn-block" @click="saveManage">Save update</button>
    </AppModal>
  </div>
</template>

<style scoped>
.assign-row { gap: 6px; font-size: 0.86rem; color: var(--c-text-soft); }
.remark { display: flex; align-items: flex-start; gap: 8px; background: var(--c-bg); border-radius: 10px; padding: 10px 12px; font-size: 0.86rem; }
.ai-note { display: flex; align-items: center; gap: 7px; font-size: 0.84rem; }
</style>
