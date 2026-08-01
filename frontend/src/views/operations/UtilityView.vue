<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const pageRef = ref(null)
const editing = ref({})
const errors = ref({})
const readingNotice = ref('')

const totalConsumption = computed(() => data.meters.reduce((sum, meter) => sum + consumption(meter), 0))
const waterMeters = computed(() => data.meters.filter((meter) => meter.block.includes('Water')).length)
const currentMonth = computed(() => data.meters[0]?.month || 'Current month')

function consumption(meter) {
  return Math.max(0, meter.curr - meter.prev)
}

function startEdit(meter) {
  editing.value[meter.id] = meter.curr
  errors.value[meter.id] = ''
}

async function save(meter) {
  const next = Number(editing.value[meter.id])
  if (!Number.isFinite(next) || next < meter.prev) {
    errors.value[meter.id] = `Current reading must be at least ${meter.prev}.`
    return
  }

  await data.updateMeter(meter.id, next)
  delete editing.value[meter.id]
  delete errors.value[meter.id]
  readingNotice.value = `${meter.block} updated to ${next} ${meter.unit}.`
}

function cancel(meter) {
  delete editing.value[meter.id]
  delete errors.value[meter.id]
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
  <div class="utility-page" ref="pageRef">
    <PageHeader title="Utility Meters" sub="Record monthly water and electricity readings." />

    <section class="utility-hero" data-reveal>
      <div>
        <span class="utility-pill">
          <IconSymbol name="utility" :size="16" />
          {{ currentMonth }} readings
        </span>
        <h2>{{ totalConsumption.toLocaleString('en-IN') }} units recorded</h2>
        <p>Secretary can compare previous and current readings, update values, and confirm deltas without noisy tables.</p>
      </div>
      <div class="utility-stats" aria-label="Utility meter summary">
        <div>
          <span>Meters</span>
          <strong>{{ data.meters.length }}</strong>
        </div>
        <div>
          <span>Water meters</span>
          <strong>{{ waterMeters }}</strong>
        </div>
      </div>
    </section>

    <div v-if="readingNotice" class="notice-strip" role="status" data-reveal>
      <IconSymbol name="success" :size="18" />
      {{ readingNotice }}
    </div>

    <div v-if="data.errors.operations" class="notice-strip error" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.operations }}
    </div>

    <section class="meter-grid" data-reveal>
      <article v-for="meter in data.meters" :key="meter.id" class="meter-card">
        <div class="meter-top">
          <span class="icon-circle">
            <IconSymbol name="utility" :size="21" />
          </span>
          <div class="grow">
            <h3>{{ meter.block }}</h3>
            <span class="badge badge-muted">{{ meter.month }}</span>
          </div>
        </div>

        <div class="reading-grid">
          <div>
            <small>Previous</small>
            <strong>{{ meter.prev.toLocaleString('en-IN') }}</strong>
          </div>
          <span class="reading-arrow" aria-hidden="true">
            <IconSymbol name="chevron" :size="18" />
          </span>
          <label class="current-reading" :for="`meter-${meter.id}`">
            <small>Current</small>
            <input
              v-if="editing[meter.id] != null"
              :id="`meter-${meter.id}`"
              class="input"
              type="number"
              v-model="editing[meter.id]"
              :aria-invalid="!!errors[meter.id]"
              :aria-describedby="`meter-${meter.id}-error`"
            />
            <strong v-else>{{ meter.curr.toLocaleString('en-IN') }}</strong>
          </label>
        </div>

        <p v-if="errors[meter.id]" :id="`meter-${meter.id}-error`" class="field-error" role="alert">
          {{ errors[meter.id] }}
        </p>

        <div class="meter-footer">
          <span class="badge badge-info">Used {{ consumption(meter).toLocaleString('en-IN') }} {{ meter.unit }}</span>
          <div v-if="editing[meter.id] != null" class="meter-actions">
            <button class="btn btn-ghost btn-sm" type="button" @click="cancel(meter)">Cancel</button>
            <button class="btn btn-primary btn-sm" type="button" @click="save(meter)">Save</button>
          </div>
          <button v-else class="btn btn-sm" type="button" @click="startEdit(meter)">
            Update reading
          </button>
        </div>
      </article>
    </section>
  </div>
</template>

<style scoped>
.utility-page {
  display: grid;
  gap: 16px;
}

.utility-hero {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.utility-pill,
.notice-strip,
.meter-top,
.meter-footer,
.meter-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.utility-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.utility-hero h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.utility-hero p,
.utility-stats span,
.reading-grid small {
  margin: 0;
  color: var(--c-text-soft);
}

.utility-hero p {
  margin-top: 6px;
  max-width: 62ch;
}

.utility-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.utility-stats div {
  min-height: 86px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.utility-stats span,
.reading-grid small {
  font-size: 0.84rem;
}

.utility-stats strong {
  display: block;
  margin-top: 12px;
  font-size: 1.55rem;
  font-variant-numeric: tabular-nums;
}

.notice-strip {
  border-radius: 12px;
  padding: 11px 12px;
  background: var(--c-success-soft);
  color: var(--c-success);
  font-size: 0.86rem;
  font-weight: 700;
}

.notice-strip.error {
  background: var(--c-danger-soft);
  color: var(--c-danger);
}

.meter-grid {
  display: grid;
  gap: 14px;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
}

.meter-card {
  display: grid;
  gap: 16px;
  border: 1px solid var(--c-border);
  border-radius: 16px;
  padding: 16px;
  background: var(--c-surface);
  box-shadow: var(--shadow-sm);
}

.meter-top h3 {
  margin-bottom: 6px;
  font-size: 1.02rem;
}

.reading-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr);
  align-items: center;
  gap: 10px;
}

.reading-grid div,
.current-reading {
  display: grid;
  gap: 5px;
  min-height: 74px;
  border-radius: 12px;
  padding: 12px;
  background: var(--c-surface-muted);
}

.reading-grid strong {
  font-size: 1.25rem;
  font-variant-numeric: tabular-nums;
}

.reading-arrow {
  color: var(--c-text-faint);
}

.current-reading .input {
  padding: 6px 8px;
}

.meter-footer {
  justify-content: space-between;
  flex-wrap: wrap;
}

.field-error {
  margin: -6px 0 0;
  color: var(--c-danger);
  font-size: 0.82rem;
  font-weight: 700;
}

@media (min-width: 760px) {
  .utility-hero {
    grid-template-columns: 1fr 280px;
    align-items: center;
  }
}

@media (max-width: 520px) {
  .reading-grid {
    grid-template-columns: 1fr;
  }

  .reading-arrow {
    display: none;
  }
}
</style>
