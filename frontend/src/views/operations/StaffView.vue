<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const pageRef = ref(null)
const showAdd = ref(false)
const form = ref({ name: '', role: 'Housekeeping', shift: 'Morning', phone: '' })
const touched = ref({ name: false, phone: false })
const success = ref('')
const attendanceNotice = ref('')
const busy = ref(false)

const presentCount = computed(() => data.staff.filter((staff) => staff.present).length)
const absentCount = computed(() => data.staff.length - presentCount.value)
const attendancePct = computed(() => data.staff.length ? Math.round((presentCount.value / data.staff.length) * 100) : 0)
const roleIcon = {
  Security: 'guard',
  Gardener: 'leaf',
  Electrician: 'utility',
  Housekeeping: 'cleaning',
  Plumber: 'maintenance',
}
const formErrors = computed(() => ({
  name: touched.value.name && !form.value.name.trim() ? 'Staff name is required.' : '',
  phone: touched.value.phone && !form.value.phone.trim() ? 'Phone number is required for roster follow-up.' : '',
}))
const hasErrors = computed(() => Object.values(formErrors.value).some(Boolean))

function openAdd() {
  form.value = { name: '', role: 'Housekeeping', shift: 'Morning', phone: '' }
  touched.value = { name: false, phone: false }
  success.value = ''
  showAdd.value = true
}

async function togglePresent(staff) {
  await data.toggleStaffPresent(staff.id)
  attendanceNotice.value = `${staff.name} marked ${staff.present ? 'present' : 'absent'}.`
}

async function add() {
  touched.value = { name: true, phone: true }
  if (hasErrors.value) return

  busy.value = true
  try {
    await data.addStaff({
      name: form.value.name.trim(),
      role: form.value.role,
      shift: form.value.shift,
      phone: form.value.phone.trim(),
    })
    success.value = `${form.value.name.trim()} was added to the roster.`
    form.value = { name: '', role: 'Housekeeping', shift: 'Morning', phone: '' }
    touched.value = { name: false, phone: false }
  } finally {
    busy.value = false
  }
}

onMounted(async () => {
  await data.loadOperations().catch(() => {})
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
  <div class="staff-page" ref="pageRef">
    <PageHeader title="Staff Management" :sub="`${presentCount}/${data.staff.length} present today`">
      <template #actions>
        <button class="btn btn-primary" type="button" @click="openAdd">
          <IconSymbol name="staff" :size="17" />
          Add staff
        </button>
      </template>
    </PageHeader>

    <section class="staff-hero" data-reveal>
      <div>
        <span class="staff-pill">
          <IconSymbol name="staff" :size="16" />
          Daily roster
        </span>
        <h2>{{ attendancePct }}% attendance marked</h2>
        <p>Secretary can review shifts, phone contacts, roles, and attendance state in one clean roster.</p>
      </div>
      <div class="staff-stats" aria-label="Staff attendance summary">
        <div>
          <span>Present</span>
          <strong>{{ presentCount }}</strong>
        </div>
        <div>
          <span>Absent</span>
          <strong>{{ absentCount }}</strong>
        </div>
      </div>
    </section>

    <div v-if="attendanceNotice" class="notice-strip" role="status" data-reveal>
      <IconSymbol name="success" :size="18" />
      {{ attendanceNotice }}
    </div>

    <div v-if="data.errors.operations" class="notice-strip error" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.operations }}
    </div>

    <section class="card card-pad-0" data-reveal>
      <ul class="list">
        <li v-for="staff in data.staff" :key="staff.id" class="list-row staff-row">
          <span class="icon-circle" :class="{ absent: !staff.present }">
            <IconSymbol :name="roleIcon[staff.role] || 'staff'" :size="21" />
          </span>
          <div class="grow staff-copy">
            <div class="staff-title">{{ staff.name }}</div>
            <div class="staff-meta">
              <span>{{ staff.role }}</span>
              <span>{{ staff.shift }} shift</span>
              <span>{{ staff.phone }}</span>
            </div>
          </div>
          <button
            class="btn btn-sm"
            type="button"
            :class="staff.present ? 'btn-success' : 'btn-ghost'"
            @click="togglePresent(staff)"
          >
            <IconSymbol :name="staff.present ? 'success' : 'error'" :size="15" />
            {{ staff.present ? 'Present' : 'Absent' }}
          </button>
        </li>
      </ul>
    </section>

    <AppModal v-if="showAdd" title="Add staff member" @close="showAdd = false">
      <div v-if="success" class="success-strip" role="status">
        <IconSymbol name="success" :size="18" />
        {{ success }}
      </div>

      <label class="field" for="staff-name">
        <span>Name</span>
        <input
          id="staff-name"
          class="input"
          v-model="form.name"
          placeholder="e.g. Mahesh Kumar"
          :aria-invalid="!!formErrors.name"
          aria-describedby="staff-name-error"
          @blur="touched.name = true"
        />
      </label>
      <p id="staff-name-error" v-if="formErrors.name" class="field-error">{{ formErrors.name }}</p>

      <label class="field" for="staff-role">
        <span>Role</span>
        <select id="staff-role" class="select" v-model="form.role">
          <option>Housekeeping</option>
          <option>Gardener</option>
          <option>Security</option>
          <option>Electrician</option>
          <option>Plumber</option>
        </select>
      </label>

      <label class="field" for="staff-shift">
        <span>Shift</span>
        <select id="staff-shift" class="select" v-model="form.shift">
          <option>Morning</option>
          <option>Day</option>
          <option>Night</option>
          <option>On-call</option>
        </select>
      </label>

      <label class="field" for="staff-phone">
        <span>Phone</span>
        <input
          id="staff-phone"
          class="input"
          v-model="form.phone"
          placeholder="Masked or full contact number"
          :aria-invalid="!!formErrors.phone"
          aria-describedby="staff-phone-error"
          @blur="touched.phone = true"
        />
      </label>
      <p id="staff-phone-error" v-if="formErrors.phone" class="field-error">{{ formErrors.phone }}</p>

      <button class="btn btn-primary btn-block" type="button" :disabled="busy" @click="add">
        {{ busy ? 'Adding...' : 'Add to roster' }}
      </button>
    </AppModal>
  </div>
</template>

<style scoped>
.staff-page {
  display: grid;
  gap: 16px;
}

.staff-hero {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.staff-pill,
.staff-meta,
.notice-strip,
.success-strip {
  display: flex;
  align-items: center;
  gap: 8px;
}

.notice-strip.error {
  background: var(--c-danger-soft);
  color: var(--c-danger);
}

.staff-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.staff-hero h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.staff-hero p,
.staff-stats span,
.staff-meta {
  margin: 0;
  color: var(--c-text-soft);
}

.staff-hero p {
  margin-top: 6px;
  max-width: 58ch;
}

.staff-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.staff-stats div {
  min-height: 86px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.staff-stats span,
.staff-meta {
  font-size: 0.84rem;
}

.staff-stats strong {
  display: block;
  margin-top: 12px;
  font-size: 1.55rem;
  font-variant-numeric: tabular-nums;
}

.notice-strip,
.success-strip {
  border-radius: 12px;
  padding: 11px 12px;
  background: var(--c-success-soft);
  color: var(--c-success);
  font-size: 0.86rem;
  font-weight: 700;
}

.staff-row {
  align-items: flex-start;
}

.staff-title {
  font-weight: 750;
}

.staff-meta {
  flex-wrap: wrap;
  margin-top: 6px;
}

.icon-circle.absent {
  background: var(--c-danger-soft);
  color: var(--c-danger);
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

.success-strip {
  margin-bottom: 14px;
}

@media (min-width: 760px) {
  .staff-hero {
    grid-template-columns: 1fr 280px;
    align-items: center;
  }
}

@media (max-width: 640px) {
  .staff-row {
    flex-wrap: wrap;
  }

  .staff-row .btn {
    width: calc(100% - 54px);
    margin-left: 54px;
  }
}
</style>
