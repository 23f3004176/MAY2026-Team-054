<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { useAuthStore } from '@/stores/auth'
import { ROLES } from '@/config/roles'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const auth = useAuthStore()
const pageRef = ref(null)

const isResident = computed(() => auth.role === ROLES.RESIDENT)
const canManage = computed(() => auth.role === ROLES.SECRETARY)
const showRaise = ref(false)
const manageTarget = ref(null)
const filter = ref('all')
const success = ref('')
const manageSuccess = ref('')

const form = ref({ title: '', category: 'Plumbing', priority: 'medium' })
const touched = ref({ title: false })
const edit = ref({ status: 'open', remarks: '', assignee: '' })

const statusOptions = ['all', 'open', 'in-progress', 'resolved']
const workflow = ['open', 'in-progress', 'resolved']
const statusBadge = { open: 'badge-warn', 'in-progress': 'badge-info', resolved: 'badge-success' }
const statusCopy = {
  open: 'Open',
  'in-progress': 'In progress',
  resolved: 'Resolved',
}
const priorityBadge = { low: 'badge-muted', medium: 'badge-info', high: 'badge-danger' }
const vendorByCategory = {
  Plumbing: 'FixIt Plumbers',
  Electrical: 'BrightSpark Electricals',
  Lift: 'OtisCare',
  Housekeeping: 'CleanCo',
  Security: 'SecureForce',
  Other: 'Secretary review',
}

const scopedComplaints = computed(() =>
  isResident.value ? data.complaints.filter((complaint) => complaint.flat === auth.profile.flat) : data.complaints)
const statusCounts = computed(() => statusOptions.reduce((acc, status) => {
  acc[status] = status === 'all'
    ? scopedComplaints.value.length
    : scopedComplaints.value.filter((complaint) => complaint.status === status).length
  return acc
}, {}))
const list = computed(() => {
  if (filter.value === 'all') return scopedComplaints.value
  return scopedComplaints.value.filter((complaint) => complaint.status === filter.value)
})
const highPriorityCount = computed(() => scopedComplaints.value.filter((complaint) => complaint.priority === 'high' && complaint.status !== 'resolved').length)
const routedCount = computed(() => scopedComplaints.value.filter((complaint) => complaint.aiRouted).length)
const formErrors = computed(() => ({
  title: touched.value.title && !form.value.title.trim() ? 'Describe the complaint before submitting.' : '',
}))
const hasErrors = computed(() => Object.values(formErrors.value).some(Boolean))

function statusIndex(status) {
  return workflow.indexOf(status)
}

function openRaise() {
  form.value = { title: '', category: data.complaintCategories[0] || 'Plumbing', priority: 'medium' }
  touched.value = { title: false }
  success.value = ''
  showRaise.value = true
}

async function raise() {
  touched.value = { title: true }
  if (hasErrors.value) return

  try {
    await data.addComplaint({
      title: form.value.title.trim(),
      category: form.value.category,
      priority: form.value.priority,
      flat: auth.profile.flat,
    })
    success.value = 'Complaint submitted and routed by the backend.'
    form.value = { title: '', category: data.complaintCategories[0] || 'Plumbing', priority: 'medium' }
    touched.value = { title: false }
  } catch (error) {
    data.setError('complaints', error)
  }
}

function openManage(complaint) {
  manageTarget.value = complaint
  edit.value = { status: complaint.status, remarks: complaint.remarks, assignee: complaint.assignee || '' }
  manageSuccess.value = ''
}

async function saveManage() {
  try {
    await data.updateComplaint(manageTarget.value.id, {
      status: edit.value.status,
      remarks: edit.value.remarks.trim(),
      assignee: edit.value.assignee.trim(),
    })
    manageSuccess.value = `${manageTarget.value.title} was updated for the resident.`
  } catch (error) {
    data.setError('complaints', error)
  }
}

onMounted(() => {
  data.loadComplaints().catch(() => {})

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
  <div class="complaints-page" ref="pageRef">
    <PageHeader
      title="Complaints"
      :sub="isResident ? 'Raise and track your society issues.' : 'Review, assign, and update resident complaints.'"
    >
      <template #actions>
        <button v-if="isResident" class="btn btn-primary" type="button" @click="openRaise">
          <IconSymbol name="complaint" :size="17" />
          Raise complaint
        </button>
      </template>
    </PageHeader>

    <div v-if="data.errors.complaints" class="notice-strip" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.complaints }}
    </div>

    <section class="complaint-hero" data-reveal>
      <div>
        <span class="complaint-pill">
          <IconSymbol name="assistant" :size="16" />
          {{ isResident ? 'Resident tracking' : 'Management queue' }}
        </span>
        <h2>{{ statusCounts.open || 0 }} open, {{ statusCounts['in-progress'] || 0 }} in progress</h2>
        <p>
          {{ isResident
            ? 'Each complaint shows status, assignment, remarks, and where AI routing helped.'
            : 'Filter live complaints, assign owners, and leave resident-visible progress remarks.' }}
        </p>
      </div>
      <div class="complaint-stats" aria-label="Complaint summary">
        <div>
          <span>High priority</span>
          <strong>{{ highPriorityCount }}</strong>
        </div>
        <div>
          <span>AI routed</span>
          <strong>{{ routedCount }}</strong>
        </div>
      </div>
    </section>

    <section class="tabs complaint-tabs" data-reveal aria-label="Complaint status filter">
      <button
        v-for="item in statusOptions"
        :key="item"
        class="tab"
        type="button"
        :class="{ active: filter === item }"
        :aria-pressed="filter === item"
        @click="filter = item"
      >
        {{ item === 'all' ? 'All' : statusCopy[item] }}
        <span>{{ statusCounts[item] || 0 }}</span>
      </button>
    </section>

    <section v-if="list.length" class="complaint-list" data-reveal>
      <article v-for="complaint in list" :key="complaint.id" class="complaint-card">
        <div class="complaint-main">
          <span class="icon-circle" :class="complaint.status">
            <IconSymbol name="complaint" :size="20" />
          </span>
          <div class="grow">
            <div class="complaint-title-row">
              <h3>{{ complaint.title }}</h3>
              <span class="badge" :class="statusBadge[complaint.status]">{{ statusCopy[complaint.status] }}</span>
            </div>
            <div class="complaint-meta">
              <span>{{ complaint.category }}</span>
              <span>Flat {{ complaint.flat }}</span>
              <span>{{ complaint.created }}</span>
              <span class="badge" :class="priorityBadge[complaint.priority]">{{ complaint.priority }} priority</span>
            </div>
          </div>
        </div>

        <div class="status-rail" aria-label="Complaint status timeline">
          <span
            v-for="(step, index) in workflow"
            :key="step"
            class="rail-step"
            :class="{ done: index <= statusIndex(complaint.status) }"
          >
            <i aria-hidden="true"></i>
            <b>{{ statusCopy[step] }}</b>
          </span>
        </div>

        <div class="detail-grid">
          <div class="detail-box">
            <small>Assigned owner</small>
            <strong>{{ complaint.assignee || 'Awaiting assignment' }}</strong>
          </div>
          <div class="detail-box">
            <small>Resident update</small>
            <strong>{{ complaint.remarks || 'No remarks added yet' }}</strong>
          </div>
        </div>

        <div v-if="complaint.aiRouted" class="ai-routing">
          <IconSymbol name="assistant" :size="16" />
          <span>
            AI routed this {{ (complaint.category || 'reported').toLowerCase() }} issue to
            <strong>{{ complaint.assignee || vendorByCategory[complaint.category] }}</strong>
            for faster triage.
          </span>
        </div>
        <div v-else class="ai-routing muted-routing">
          <IconSymbol name="assistant" :size="16" />
          <span>AI could not confidently route this complaint, so the secretary should review it.</span>
        </div>

        <button v-if="canManage" class="btn btn-sm" type="button" @click="openManage(complaint)">
          <IconSymbol name="assigned" :size="15" />
          Update status
        </button>
      </article>
    </section>

    <div v-else class="empty-state" data-reveal>
      <IconSymbol name="complaint" :size="38" />
      <strong>No complaints in this view</strong>
      <span>{{ isResident ? 'Raise a complaint when something needs attention.' : 'Try another status filter or wait for new resident issues.' }}</span>
    </div>

    <AppModal v-if="showRaise" title="Raise a complaint" @close="showRaise = false">
      <div v-if="success" class="success-strip" role="status">
        <IconSymbol name="success" :size="18" />
        {{ success }}
      </div>

      <label class="field" for="complaint-title">
        <span>What is the issue?</span>
        <input
          id="complaint-title"
          class="input"
          v-model="form.title"
          placeholder="e.g. Water leak near basement ramp"
          :aria-invalid="!!formErrors.title"
          aria-describedby="complaint-title-error"
          @blur="touched.title = true"
        />
      </label>
      <p id="complaint-title-error" v-if="formErrors.title" class="field-error" role="alert">{{ formErrors.title }}</p>

      <label class="field" for="complaint-category">
        <span>Category</span>
        <select id="complaint-category" class="select" v-model="form.category">
          <option v-for="category in data.complaintCategories" :key="category">{{ category }}</option>
        </select>
      </label>

      <label class="field" for="complaint-priority">
        <span>Priority</span>
        <select id="complaint-priority" class="select" v-model="form.priority">
          <option>low</option>
          <option>medium</option>
          <option>high</option>
        </select>
      </label>

      <div class="ai-note">
        <IconSymbol name="assistant" :size="16" />
        <span>
          AI routing suggests <strong>{{ vendorByCategory[form.category] }}</strong> for this category.
          The secretary can adjust the owner after review.
        </span>
      </div>

      <button class="btn btn-primary btn-block" type="button" @click="raise">
        Submit complaint
      </button>
    </AppModal>

    <AppModal v-if="manageTarget" title="Update complaint" @close="manageTarget = null">
      <div v-if="manageSuccess" class="success-strip" role="status">
        <IconSymbol name="success" :size="18" />
        {{ manageSuccess }}
      </div>

      <div class="manage-summary">
        <strong>{{ manageTarget.title }}</strong>
        <span>Flat {{ manageTarget.flat }} · {{ manageTarget.category }} · {{ manageTarget.priority }} priority</span>
      </div>

      <label class="field" for="complaint-status">
        <span>Status</span>
        <select id="complaint-status" class="select" v-model="edit.status">
          <option>open</option>
          <option>in-progress</option>
          <option>resolved</option>
        </select>
      </label>

      <label class="field" for="complaint-assignee">
        <span>Assign to vendor or staff</span>
        <input id="complaint-assignee" class="input" v-model="edit.assignee" placeholder="Shown from backend routing" disabled />
      </label>

      <label class="field" for="complaint-remarks">
        <span>Remarks visible to resident</span>
        <textarea id="complaint-remarks" class="textarea" v-model="edit.remarks" placeholder="Progress update for the resident"></textarea>
      </label>

      <button class="btn btn-primary btn-block" type="button" @click="saveManage">
        Save update
      </button>
    </AppModal>
  </div>
</template>

<style scoped>
.complaints-page {
  display: grid;
  gap: 16px;
}

.complaint-hero {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.complaint-pill,
.complaint-meta,
.ai-routing,
.success-strip {
  display: flex;
  align-items: center;
  gap: 8px;
}

.complaint-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.complaint-hero h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.complaint-hero p,
.complaint-meta,
.detail-box small,
.ai-routing,
.empty-state span,
.manage-summary span {
  margin: 0;
  color: var(--c-text-soft);
}

.complaint-hero p {
  margin-top: 6px;
  max-width: 62ch;
}

.complaint-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.complaint-stats div {
  min-height: 86px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.complaint-stats span,
.complaint-meta,
.ai-routing,
.manage-summary span {
  font-size: 0.84rem;
}

.complaint-stats strong {
  display: block;
  margin-top: 12px;
  font-size: 1.55rem;
  font-variant-numeric: tabular-nums;
}

.complaint-tabs .tab {
  gap: 8px;
}

.complaint-tabs span {
  display: inline-grid;
  min-width: 22px;
  height: 22px;
  place-items: center;
  border-radius: 999px;
  background: color-mix(in oklch, currentColor, transparent 88%);
  font-size: 0.75rem;
}

.complaint-list {
  display: grid;
  gap: 12px;
}

.complaint-card {
  display: grid;
  gap: 14px;
  border: 1px solid var(--c-border);
  border-radius: 16px;
  padding: 16px;
  background: var(--c-surface);
  box-shadow: var(--shadow-sm);
}

.complaint-main {
  display: flex;
  align-items: flex-start;
  gap: 12px;
}

.complaint-title-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.complaint-title-row h3 {
  font-size: 1.02rem;
}

.complaint-meta {
  flex-wrap: wrap;
  margin-top: 7px;
}

.icon-circle.open {
  background: var(--c-warn-soft);
  color: var(--c-warn);
}

.icon-circle.in-progress {
  background: var(--c-info-soft);
  color: var(--c-info);
}

.icon-circle.resolved {
  background: var(--c-success-soft);
  color: var(--c-success);
}

.status-rail {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}

.rail-step {
  display: grid;
  gap: 6px;
  color: var(--c-text-faint);
  font-size: 0.78rem;
  font-weight: 750;
}

.rail-step i {
  display: block;
  height: 6px;
  border-radius: 999px;
  background: #eef0f5;
}

.rail-step.done {
  color: var(--c-primary);
}

.rail-step.done i {
  background: var(--c-primary);
}

.detail-grid {
  display: grid;
  gap: 10px;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
}

.detail-box {
  border-radius: 12px;
  padding: 12px;
  background: var(--c-surface-muted);
}

.detail-box small {
  display: block;
  font-size: 0.74rem;
  font-weight: 800;
}

.detail-box strong {
  display: block;
  margin-top: 4px;
  font-size: 0.9rem;
}

.ai-routing {
  align-items: flex-start;
  border-radius: 12px;
  padding: 10px 12px;
  background: var(--c-info-soft);
  color: var(--c-info);
}

.muted-routing {
  background: var(--c-surface-muted);
  color: var(--c-text-soft);
}

.field > span {
  display: block;
  margin-bottom: 6px;
  color: var(--c-text-soft);
  font-size: 0.82rem;
  font-weight: 700;
}

.field-error {
  margin: -8px 0 12px;
  color: var(--c-danger);
  font-size: 0.82rem;
  font-weight: 700;
}

.ai-note,
.manage-summary {
  border: 1px solid var(--c-border);
  border-radius: 12px;
  padding: 12px;
  margin-bottom: 14px;
  background: var(--c-surface-muted);
}

.ai-note {
  display: flex;
  gap: 8px;
  align-items: flex-start;
  color: var(--c-text-soft);
  font-size: 0.86rem;
}

.manage-summary {
  display: grid;
  gap: 4px;
}

.success-strip {
  margin-bottom: 14px;
  border-radius: 12px;
  padding: 11px 12px;
  background: var(--c-success-soft);
  color: var(--c-success);
  font-size: 0.86rem;
  font-weight: 700;
}

.empty-state {
  display: grid;
  place-items: center;
  gap: 8px;
  border: 1px dashed var(--c-border);
  border-radius: 16px;
  padding: 36px 16px;
  color: var(--c-text-soft);
  text-align: center;
}

@media (min-width: 760px) {
  .complaint-hero {
    grid-template-columns: 1fr 280px;
    align-items: center;
  }
}

@media (max-width: 640px) {
  .complaint-main,
  .complaint-title-row {
    flex-wrap: wrap;
  }

  .complaint-title-row .badge {
    width: fit-content;
  }
}
</style>
