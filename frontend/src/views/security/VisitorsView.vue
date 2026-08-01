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
const verifyTarget = ref(null)
const otpInput = ref('')
const otpError = ref('')
const verifySuccess = ref(false)
const form = ref({ name: '', flat: '', purpose: 'Delivery' })
const touched = ref({ name: false, flat: false })
const logSuccess = ref('')

const awaitingCount = computed(() => data.visitors.filter((visitor) => visitor.status === 'awaiting').length)
const insideCount = computed(() => data.visitors.filter((visitor) => visitor.status === 'inside').length)
const verifiedCount = computed(() => data.visitors.filter((visitor) => visitor.status === 'verified').length)
const formErrors = computed(() => ({
  name: touched.value.name && !form.value.name.trim() ? 'Visitor name is required.' : '',
  flat: touched.value.flat && !form.value.flat.trim() ? 'Flat number is required.' : '',
}))
const hasFormErrors = computed(() => Object.values(formErrors.value).some(Boolean))

const statusBadge = {
  awaiting: 'badge-warn',
  verified: 'badge-success',
  inside: 'badge-info',
}
const statusLabel = {
  awaiting: 'OTP pending',
  verified: 'Verified',
  inside: 'Inside',
}
const purposeIcon = {
  Delivery: 'courier',
  Service: 'maintenance',
  Personal: 'visitor',
  Cab: 'visitor',
}

function openVerify(visitor) {
  verifyTarget.value = visitor
  otpInput.value = ''
  otpError.value = ''
  verifySuccess.value = false
}

async function doVerify() {
  otpError.value = ''
  if (!otpInput.value.trim()) {
    otpError.value = 'Enter the 4-digit OTP before verifying.'
    return
  }

  if (await data.verifyVisitor(verifyTarget.value.id, otpInput.value.trim())) {
    verifySuccess.value = true
  } else {
    otpError.value = data.errors.security || 'Incorrect OTP. Ask the visitor for the code shared with the resident.'
  }
}

async function allowInside(id = verifyTarget.value?.id) {
  if (!id) return
  await data.visitorInside(id).catch(() => {})
  verifyTarget.value = null
}

function openLogVisitor() {
  form.value = { name: '', flat: '', purpose: 'Delivery' }
  touched.value = { name: false, flat: false }
  logSuccess.value = ''
  showAdd.value = true
}

async function addVisitor() {
  touched.value = { name: true, flat: true }
  if (hasFormErrors.value) return

  try {
    await data.addVisitor({
      name: form.value.name.trim(),
      flat: form.value.flat.trim().toUpperCase(),
      purpose: form.value.purpose,
    })
    logSuccess.value = `${form.value.name.trim()} was logged in the backend.`
    form.value = { name: '', flat: '', purpose: 'Delivery' }
    touched.value = { name: false, flat: false }
  } catch (error) {
    data.setError('security', error)
  }
}

onMounted(() => {
  data.loadSecurity().catch(() => {})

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
  <div class="visitor-page" ref="pageRef">
    <PageHeader title="Visitor Verification" sub="Verify guests, deliveries, and service entries before access.">
      <template #actions>
        <button class="btn btn-primary" type="button" @click="openLogVisitor">
          <IconSymbol name="visitor" :size="17" />
          Log visitor
        </button>
      </template>
    </PageHeader>

    <div v-if="data.errors.security" class="notice-strip" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.security }}
    </div>

    <section class="gate-panel" data-reveal>
      <div>
        <span class="gate-pill">
          <IconSymbol name="shield" :size="16" />
          Gate 1 live queue
        </span>
        <h2>{{ awaitingCount }} awaiting OTP check</h2>
        <p>Resident-approved visitors can be verified quickly while walk-ins stay traceable.</p>
      </div>
      <div class="gate-stats" aria-label="Visitor status summary">
        <div>
          <span>Verified</span>
          <strong>{{ verifiedCount }}</strong>
        </div>
        <div>
          <span>Inside</span>
          <strong>{{ insideCount }}</strong>
        </div>
      </div>
    </section>

    <section class="card card-pad-0" data-reveal>
      <div class="queue-head">
        <div>
          <h3>Visitor queue</h3>
          <p>Identity, flat, purpose, time, and gate status are visible before action.</p>
        </div>
      </div>

      <ul class="list">
        <li v-for="visitor in data.visitors" :key="visitor.id" class="list-row visitor-row">
          <span class="icon-circle" :class="visitor.status">
            <IconSymbol :name="purposeIcon[visitor.purpose] || 'visitor'" :size="21" />
          </span>
          <div class="grow visitor-copy">
            <div class="visitor-title">{{ visitor.name }}</div>
            <div class="visitor-sub">
              Flat {{ visitor.flat }} · {{ visitor.purpose }} · {{ visitor.time }}
            </div>
            <div class="visitor-tags">
              <span v-if="visitor.preApproved" class="badge badge-info">
                <IconSymbol name="visitorApproved" :size="13" />
                Pre-approved
              </span>
              <span class="badge" :class="statusBadge[visitor.status]">
                {{ statusLabel[visitor.status] || visitor.status }}
              </span>
            </div>
          </div>
          <div class="visitor-actions">
            <button
              v-if="visitor.status === 'awaiting'"
              class="btn btn-primary btn-sm"
              type="button"
              @click="openVerify(visitor)"
            >
              Verify OTP
            </button>
            <button
              v-else-if="visitor.status === 'verified'"
              class="btn btn-success btn-sm"
              type="button"
              @click="allowInside(visitor.id)"
            >
              Allow in
            </button>
            <span v-else class="inside-note">Entry recorded</span>
          </div>
        </li>
      </ul>
    </section>

    <AppModal v-if="verifyTarget" :title="verifySuccess ? 'Visitor verified' : 'Verify visitor OTP'" @close="verifyTarget = null">
      <div class="verify-card">
        <span class="icon-circle" :class="verifyTarget.status">
          <IconSymbol :name="purposeIcon[verifyTarget.purpose] || 'visitor'" :size="22" />
        </span>
        <div>
          <strong>{{ verifyTarget.name }}</strong>
          <p>Flat {{ verifyTarget.flat }} · {{ verifyTarget.purpose }} · {{ verifyTarget.time }}</p>
        </div>
      </div>

      <div v-if="verifySuccess" class="verify-success" role="status">
        <IconSymbol name="success" :size="34" />
        <strong>OTP matched</strong>
        <p>{{ verifyTarget.name }} can now be allowed inside after the guard confirms identity.</p>
        <button class="btn btn-success btn-block" type="button" @click="allowInside()">
          Allow visitor in
        </button>
      </div>

      <template v-else>
        <label class="field" for="visitor-otp">
          <span>4-digit OTP</span>
          <input
            id="visitor-otp"
            class="input otp-input"
            v-model="otpInput"
            inputmode="numeric"
            autocomplete="one-time-code"
            maxlength="4"
            placeholder="0000"
            :aria-invalid="!!otpError"
            aria-describedby="visitor-otp-error visitor-otp-help"
          />
        </label>
        <p id="visitor-otp-error" v-if="otpError" class="field-error" role="alert">{{ otpError }}</p>
        <p id="visitor-otp-help" class="helper">Ask for the resident-approved code before allowing entry.</p>
        <button class="btn btn-primary btn-block" type="button" @click="doVerify">Verify OTP</button>
      </template>
    </AppModal>

    <AppModal v-if="showAdd" title="Log a walk-in visitor" @close="showAdd = false">
      <div v-if="logSuccess" class="success-strip" role="status">
        <IconSymbol name="success" :size="18" />
        {{ logSuccess }}
      </div>

      <label class="field" for="visitor-name">
        <span>Visitor name</span>
        <input
          id="visitor-name"
          class="input"
          v-model="form.name"
          placeholder="e.g. Urban repair technician"
          :aria-invalid="!!formErrors.name"
          aria-describedby="visitor-name-error"
          @blur="touched.name = true"
        />
      </label>
      <p id="visitor-name-error" v-if="formErrors.name" class="field-error">{{ formErrors.name }}</p>

      <label class="field" for="visitor-flat">
        <span>Flat to visit</span>
        <input
          id="visitor-flat"
          class="input"
          v-model="form.flat"
          placeholder="e.g. B-1204"
          :aria-invalid="!!formErrors.flat"
          aria-describedby="visitor-flat-error"
          @blur="touched.flat = true"
        />
      </label>
      <p id="visitor-flat-error" v-if="formErrors.flat" class="field-error">{{ formErrors.flat }}</p>

      <label class="field" for="visitor-purpose">
        <span>Purpose</span>
        <select id="visitor-purpose" class="select" v-model="form.purpose">
          <option>Delivery</option>
          <option>Service</option>
          <option>Personal</option>
          <option>Cab</option>
        </select>
      </label>

      <p class="helper">A resident notification is queued and the visitor stays in OTP pending state.</p>
      <button class="btn btn-primary btn-block" type="button" @click="addVisitor">
        Generate OTP and notify resident
      </button>
    </AppModal>
  </div>
</template>

<style scoped>
.visitor-page {
  display: grid;
  gap: 16px;
}

.gate-panel {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.gate-pill,
.visitor-tags,
.success-strip {
  display: flex;
  align-items: center;
  gap: 8px;
}

.gate-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.gate-panel h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.gate-panel p,
.queue-head p,
.visitor-sub,
.verify-card p,
.verify-success p,
.helper,
.inside-note,
.demo-code {
  margin: 0;
  color: var(--c-text-soft);
}

.gate-panel p {
  margin-top: 6px;
  max-width: 58ch;
}

.gate-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.gate-stats div {
  min-height: 86px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.gate-stats span,
.visitor-sub,
.helper,
.inside-note,
.demo-code {
  font-size: 0.84rem;
}

.gate-stats strong {
  display: block;
  margin-top: 12px;
  font-size: 1.55rem;
  font-variant-numeric: tabular-nums;
}

.queue-head {
  padding: 16px;
  border-bottom: 1px solid var(--c-border);
}

.queue-head h3 {
  font-size: 1.02rem;
}

.visitor-row {
  align-items: flex-start;
}

.visitor-title {
  font-weight: 750;
}

.visitor-sub {
  margin-top: 3px;
}

.visitor-tags {
  flex-wrap: wrap;
  margin-top: 8px;
}

.visitor-actions {
  min-width: 116px;
  display: flex;
  justify-content: flex-end;
}

.icon-circle.awaiting {
  background: var(--c-warn-soft);
  color: var(--c-warn);
}

.icon-circle.verified {
  background: var(--c-success-soft);
  color: var(--c-success);
}

.icon-circle.inside {
  background: var(--c-info-soft);
  color: var(--c-info);
}

.verify-card {
  display: flex;
  gap: 12px;
  align-items: center;
  border: 1px solid var(--c-border);
  border-radius: 14px;
  padding: 12px;
  margin-bottom: 14px;
}

.otp-input {
  text-align: center;
  letter-spacing: 0.28em;
  font-size: 1.25rem;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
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

.helper {
  margin: -4px 0 14px;
}

.demo-code {
  margin-top: 10px;
  text-align: center;
  font-size: 0.78rem;
}

.verify-success {
  display: grid;
  place-items: center;
  gap: 10px;
  text-align: center;
  padding: 8px 0 0;
  color: var(--c-success);
}

.verify-success p {
  max-width: 42ch;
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

@media (min-width: 760px) {
  .gate-panel {
    grid-template-columns: 1fr 280px;
    align-items: center;
  }
}

@media (max-width: 640px) {
  .visitor-row {
    flex-wrap: wrap;
  }

  .visitor-actions {
    width: 100%;
    min-width: 0;
    justify-content: stretch;
    padding-left: 54px;
  }

  .visitor-actions .btn {
    width: 100%;
  }
}
</style>
