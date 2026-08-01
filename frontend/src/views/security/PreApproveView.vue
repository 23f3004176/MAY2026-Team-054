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
const form = ref({ name: '', purpose: 'Personal', validUntil: '', recurring: false })
const touched = ref({ name: false, validUntil: false })
const success = ref('')

const recurringCount = computed(() => data.preApprovals.filter((pass) => pass.recurring).length)
const oneTimeCount = computed(() => data.preApprovals.length - recurringCount.value)
const nextExpiry = computed(() =>
  [...data.preApprovals]
    .filter((pass) => pass.validUntil)
    .sort((a, b) => a.validUntil.localeCompare(b.validUntil))[0]?.validUntil || 'Today')

const formErrors = computed(() => ({
  name: touched.value.name && !form.value.name.trim() ? 'Visitor or group name is required.' : '',
  validUntil: touched.value.validUntil && !form.value.validUntil ? 'Choose the pass validity date.' : '',
}))
const hasErrors = computed(() => Object.values(formErrors.value).some(Boolean))

function openAdd() {
  form.value = { name: '', purpose: 'Personal', validUntil: '', recurring: false }
  touched.value = { name: false, validUntil: false }
  success.value = ''
  showAdd.value = true
}

async function add() {
  touched.value = { name: true, validUntil: true }
  if (hasErrors.value) return

  try {
    const result = await data.addPreApproval({
      name: form.value.name.trim(),
      purpose: form.value.purpose,
      validUntil: form.value.validUntil,
      recurring: form.value.recurring,
    })
    const code = result.pass_code || result.otp_code
    success.value = `${form.value.name.trim()} now has a backend entry pass${code ? `: ${code}` : '.'}`
    form.value = { name: '', purpose: 'Personal', validUntil: '', recurring: false }
    touched.value = { name: false, validUntil: false }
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
  <div class="preapprove-page" ref="pageRef">
    <PageHeader title="My Visitors" sub="Create resident-approved passes for guests, staff, and services.">
      <template #actions>
        <button class="btn btn-primary" type="button" @click="openAdd">
          <IconSymbol name="visitorApproved" :size="17" />
          Pre-approve
        </button>
      </template>
    </PageHeader>

    <div v-if="data.errors.security" class="notice-strip" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.security }}
    </div>

    <section class="pass-summary" data-reveal>
      <div>
        <span class="summary-pill">
          <IconSymbol name="visitorApproved" :size="16" />
          Resident access
        </span>
        <h2>{{ data.preApprovals.length }} active passes</h2>
        <p>Share a code with trusted visitors so the gate can verify without calls or paper slips.</p>
      </div>
      <div class="summary-grid">
        <div>
          <span>Recurring</span>
          <strong>{{ recurringCount }}</strong>
        </div>
        <div>
          <span>One-time</span>
          <strong>{{ oneTimeCount }}</strong>
        </div>
        <div>
          <span>Next expiry</span>
          <strong>{{ nextExpiry }}</strong>
        </div>
      </div>
    </section>

    <section v-if="data.preApprovals.length" class="pass-grid" data-reveal>
      <article v-for="pass in data.preApprovals" :key="pass.id" class="pass-card">
        <div class="pass-top">
          <span class="icon-circle" :class="{ recurring: pass.recurring }">
            <IconSymbol name="visitorApproved" :size="21" />
          </span>
          <span class="badge" :class="pass.recurring ? 'badge-info' : 'badge-muted'">
            {{ pass.recurring ? 'Recurring entry' : 'One-time pass' }}
          </span>
        </div>
        <h3>{{ pass.name }}</h3>
        <p>{{ pass.purpose }}</p>
        <div class="pass-code" aria-label="Visitor pass code">{{ pass.code }}</div>
        <dl class="pass-meta">
          <div>
            <dt>Valid until</dt>
            <dd>{{ pass.validUntil || 'Today' }}</dd>
          </div>
          <div>
            <dt>Gate action</dt>
            <dd>Verify code</dd>
          </div>
        </dl>
      </article>
    </section>

    <div v-else class="empty" data-reveal>
      <IconSymbol name="visitorApproved" :size="40" />
      <strong>No pre-approved visitors yet.</strong>
      <span>Create a pass before guests or staff arrive at the gate.</span>
    </div>

    <AppModal v-if="showAdd" title="Pre-approve a visitor" @close="showAdd = false">
      <div v-if="success" class="success-strip" role="status">
        <IconSymbol name="success" :size="18" />
        {{ success }}
      </div>

      <label class="field" for="pass-name">
        <span>Visitor or group name</span>
        <input
          id="pass-name"
          class="input"
          v-model="form.name"
          placeholder="e.g. House help, parents, birthday guests"
          :aria-invalid="!!formErrors.name"
          aria-describedby="pass-name-error"
          @blur="touched.name = true"
        />
      </label>
      <p id="pass-name-error" v-if="formErrors.name" class="field-error">{{ formErrors.name }}</p>

      <label class="field" for="pass-purpose">
        <span>Purpose</span>
        <select id="pass-purpose" class="select" v-model="form.purpose">
          <option>Personal</option>
          <option>Daily help</option>
          <option>Service</option>
          <option>Delivery</option>
        </select>
      </label>

      <label class="field" for="pass-valid-until">
        <span>Valid until</span>
        <input
          id="pass-valid-until"
          class="input"
          type="date"
          v-model="form.validUntil"
          :aria-invalid="!!formErrors.validUntil"
          aria-describedby="pass-valid-error"
          @blur="touched.validUntil = true"
        />
      </label>
      <p id="pass-valid-error" v-if="formErrors.validUntil" class="field-error">{{ formErrors.validUntil }}</p>

      <label class="check-row">
        <input type="checkbox" v-model="form.recurring" />
        <span>
          <strong>Recurring entry</strong>
          <small>Use for daily help, tutors, or routine service staff.</small>
        </span>
      </label>

      <button class="btn btn-primary btn-block" type="button" @click="add">
        Generate entry pass
      </button>
    </AppModal>
  </div>
</template>

<style scoped>
.preapprove-page {
  display: grid;
  gap: 16px;
}

.pass-summary {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.summary-pill,
.pass-top,
.success-strip,
.check-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.summary-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.pass-summary h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.pass-summary p,
.pass-card p,
.check-row small,
.empty span {
  margin: 0;
  color: var(--c-text-soft);
}

.pass-summary p {
  margin-top: 6px;
  max-width: 58ch;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.summary-grid div {
  min-height: 86px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.summary-grid span {
  display: block;
  color: var(--c-text-soft);
  font-size: 0.84rem;
}

.summary-grid strong {
  display: block;
  margin-top: 12px;
  font-size: 1.1rem;
  font-variant-numeric: tabular-nums;
}

.pass-grid {
  display: grid;
  gap: 14px;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
}

.pass-card {
  display: grid;
  gap: 10px;
  border: 1px solid var(--c-border);
  border-radius: 16px;
  padding: 16px;
  background: var(--c-surface);
  box-shadow: var(--shadow-sm);
}

.pass-top {
  justify-content: space-between;
}

.pass-card h3 {
  font-size: 1.04rem;
}

.pass-code {
  width: fit-content;
  border-radius: 12px;
  padding: 9px 12px;
  background: var(--c-primary-soft);
  color: var(--c-primary);
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 1.2rem;
  font-weight: 850;
  letter-spacing: 0.1em;
}

.pass-meta {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin: 0;
}

.pass-meta div {
  border-radius: 12px;
  padding: 10px;
  background: var(--c-surface-muted);
}

.pass-meta dt {
  color: var(--c-text-faint);
  font-size: 0.74rem;
  font-weight: 750;
}

.pass-meta dd {
  margin: 3px 0 0;
  color: var(--c-text);
  font-size: 0.84rem;
  font-weight: 750;
}

.icon-circle.recurring {
  background: var(--c-info-soft);
  color: var(--c-info);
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

.check-row {
  align-items: flex-start;
  margin: 4px 0 16px;
  border: 1px solid var(--c-border);
  border-radius: 12px;
  padding: 12px;
}

.check-row input {
  margin-top: 3px;
  width: 18px;
  height: 18px;
  accent-color: var(--c-primary);
}

.check-row span {
  display: grid;
  gap: 2px;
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

.empty {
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
  .pass-summary {
    grid-template-columns: 1fr 300px;
    align-items: center;
  }
}

@media (max-width: 520px) {
  .pass-meta {
    grid-template-columns: 1fr;
  }
}
</style>
