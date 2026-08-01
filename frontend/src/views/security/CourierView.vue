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
const form = ref({ company: '', flat: '' })
const touched = ref({ company: false, flat: false })
const success = ref('')
const collectedNotice = ref('')

const atGateCount = computed(() => data.couriers.filter((courier) => courier.status === 'at-gate').length)
const collectedCount = computed(() => data.couriers.filter((courier) => courier.status === 'collected').length)
const formErrors = computed(() => ({
  company: touched.value.company && !form.value.company.trim() ? 'Courier or company name is required.' : '',
  flat: touched.value.flat && !form.value.flat.trim() ? 'Flat number is required.' : '',
}))
const hasErrors = computed(() => Object.values(formErrors.value).some(Boolean))

function openAdd() {
  form.value = { company: '', flat: '' }
  touched.value = { company: false, flat: false }
  success.value = ''
  showAdd.value = true
}

async function add() {
  touched.value = { company: true, flat: true }
  if (hasErrors.value) return

  try {
    await data.addCourier({
      company: form.value.company.trim(),
      flat: form.value.flat.trim().toUpperCase(),
    })
    success.value = `${form.value.company.trim()} package logged in the backend.`
    form.value = { company: '', flat: '' }
    touched.value = { company: false, flat: false }
  } catch (error) {
    data.setError('security', error)
  }
}

async function markCollected(courier) {
  try {
    await data.collectCourier(courier.id)
    collectedNotice.value = `${courier.company} for flat ${courier.flat} was marked collected.`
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
  <div class="courier-page" ref="pageRef">
    <PageHeader title="Courier & Deliveries" sub="Track packages at the gate and close the resident handoff loop.">
      <template #actions>
        <button class="btn btn-primary" type="button" @click="openAdd">
          <IconSymbol name="courier" :size="17" />
          Log courier
        </button>
      </template>
    </PageHeader>

    <div v-if="data.errors.security" class="notice-strip" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.security }}
    </div>

    <section class="courier-panel" data-reveal>
      <div>
        <span class="courier-pill">
          <IconSymbol name="courier" :size="16" />
          Gate package desk
        </span>
        <h2>{{ atGateCount }} waiting for pickup</h2>
        <p>Every package has a flat number, arrival time, collection state, and resident notification copy.</p>
      </div>
      <div class="courier-stats" aria-label="Courier status summary">
        <div>
          <span>At gate</span>
          <strong>{{ atGateCount }}</strong>
        </div>
        <div>
          <span>Collected</span>
          <strong>{{ collectedCount }}</strong>
        </div>
      </div>
    </section>

    <div v-if="collectedNotice" class="notice-strip" role="status" data-reveal>
      <IconSymbol name="success" :size="18" />
      {{ collectedNotice }}
    </div>

    <section class="card card-pad-0" data-reveal>
      <div class="courier-head">
        <div>
          <h3>Courier queue</h3>
          <p>At-gate parcels stay prominent until a guard records resident collection.</p>
        </div>
      </div>

      <ul class="list">
        <li v-for="courier in data.couriers" :key="courier.id" class="list-row courier-row">
          <span class="icon-circle" :class="{ collected: courier.status === 'collected' }">
            <IconSymbol :name="courier.status === 'collected' ? 'courierDone' : 'courier'" :size="21" />
          </span>
          <div class="grow courier-copy">
            <div class="courier-title">{{ courier.company }}</div>
            <div class="courier-sub">Flat {{ courier.flat }} · {{ courier.time }}</div>
            <div class="notification-copy">
              <IconSymbol name="bell" :size="14" />
              {{ courier.status === 'collected'
                ? 'Resident collection has been recorded.'
                : `Notify flat ${courier.flat}: package is waiting at Gate 1.` }}
            </div>
          </div>
          <div class="courier-actions">
            <span class="badge" :class="courier.status === 'collected' ? 'badge-success' : 'badge-warn'">
              {{ courier.status === 'collected' ? 'Collected' : 'At gate' }}
            </span>
            <button
              v-if="courier.status === 'at-gate'"
              class="btn btn-success btn-sm"
              type="button"
              @click="markCollected(courier)"
            >
              Mark collected
            </button>
          </div>
        </li>
      </ul>
    </section>

    <AppModal v-if="showAdd" title="Log a courier delivery" @close="showAdd = false">
      <div v-if="success" class="success-strip" role="status">
        <IconSymbol name="success" :size="18" />
        {{ success }}
      </div>

      <label class="field" for="courier-company">
        <span>Courier or company</span>
        <input
          id="courier-company"
          class="input"
          v-model="form.company"
          placeholder="e.g. Amazon, Blue Dart"
          :aria-invalid="!!formErrors.company"
          aria-describedby="courier-company-error"
          @blur="touched.company = true"
        />
      </label>
      <p id="courier-company-error" v-if="formErrors.company" class="field-error">{{ formErrors.company }}</p>

      <label class="field" for="courier-flat">
        <span>Flat</span>
        <input
          id="courier-flat"
          class="input"
          v-model="form.flat"
          placeholder="e.g. A-0902"
          :aria-invalid="!!formErrors.flat"
          aria-describedby="courier-flat-error"
          @blur="touched.flat = true"
        />
      </label>
      <p id="courier-flat-error" v-if="formErrors.flat" class="field-error">{{ formErrors.flat }}</p>

      <p class="helper">The resident sees a pickup note and the package remains at gate until collected.</p>
      <button class="btn btn-primary btn-block" type="button" @click="add">
        Log and notify resident
      </button>
    </AppModal>
  </div>
</template>

<style scoped>
.courier-page {
  display: grid;
  gap: 16px;
}

.courier-panel {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.courier-pill,
.notification-copy,
.notice-strip,
.success-strip {
  display: flex;
  align-items: center;
  gap: 8px;
}

.courier-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.courier-panel h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.courier-panel p,
.courier-head p,
.courier-sub,
.notification-copy,
.helper {
  margin: 0;
  color: var(--c-text-soft);
}

.courier-panel p {
  margin-top: 6px;
  max-width: 58ch;
}

.courier-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.courier-stats div {
  min-height: 86px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.courier-stats span,
.courier-sub,
.notification-copy,
.helper {
  font-size: 0.84rem;
}

.courier-stats strong {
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

.courier-head {
  padding: 16px;
  border-bottom: 1px solid var(--c-border);
}

.courier-head h3 {
  font-size: 1.02rem;
}

.courier-row {
  align-items: flex-start;
}

.courier-title {
  font-weight: 750;
}

.courier-sub,
.notification-copy {
  margin-top: 4px;
}

.notification-copy {
  width: fit-content;
  border-radius: 999px;
  padding: 4px 9px;
  background: var(--c-surface-muted);
}

.courier-actions {
  min-width: 144px;
  display: grid;
  justify-items: end;
  gap: 8px;
}

.icon-circle.collected {
  background: var(--c-success-soft);
  color: var(--c-success);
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

.success-strip {
  margin-bottom: 14px;
}

@media (min-width: 760px) {
  .courier-panel {
    grid-template-columns: 1fr 280px;
    align-items: center;
  }
}

@media (max-width: 640px) {
  .courier-row {
    flex-wrap: wrap;
  }

  .courier-actions {
    width: 100%;
    min-width: 0;
    justify-items: stretch;
    padding-left: 54px;
  }
}
</style>
