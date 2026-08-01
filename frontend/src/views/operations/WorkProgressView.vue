<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { useAuthStore } from '@/stores/auth'
import { ROLES } from '@/config/roles'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const auth = useAuthStore()
const pageRef = ref(null)
const canEdit = computed(() => auth.role === ROLES.SECRETARY)
const notice = ref('')
const steps = [0, 25, 50, 75, 100]

const activeItems = computed(() => data.workItems.filter((item) => item.status !== 'done'))
const completedItems = computed(() => data.workItems.filter((item) => item.status === 'done'))
const avgProgress = computed(() => {
  if (!data.workItems.length) return 0
  return Math.round(data.workItems.reduce((sum, item) => sum + item.progress, 0) / data.workItems.length)
})

async function updateProgress(item, progress) {
  await data.updateWorkProgress(item.id, progress)
  notice.value = `${item.title} moved to ${progress}% complete.`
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
  <div class="work-page" ref="pageRef">
    <PageHeader title="Work Tracking" sub="Ongoing maintenance, vendors, due dates, and completion progress." />

    <section class="work-hero" data-reveal>
      <div>
        <span class="work-pill">
          <IconSymbol name="work" :size="16" />
          Project oversight
        </span>
        <h2>{{ avgProgress }}% average completion</h2>
        <p>Committee can review status at a glance while secretary can move work items through clear progress checkpoints.</p>
      </div>
      <div class="work-stats" aria-label="Work progress summary">
        <div>
          <span>In progress</span>
          <strong>{{ activeItems.length }}</strong>
        </div>
        <div>
          <span>Completed</span>
          <strong>{{ completedItems.length }}</strong>
        </div>
      </div>
    </section>

    <div v-if="notice" class="notice-strip" role="status" data-reveal>
      <IconSymbol name="success" :size="18" />
      {{ notice }}
    </div>

    <div v-if="data.errors.operations" class="notice-strip error" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.operations }}
    </div>

    <section class="work-list" data-reveal>
      <article v-for="item in data.workItems" :key="item.id" class="work-card" :class="{ completed: item.status === 'done' }">
        <div class="work-top">
          <span class="icon-circle" :class="{ completed: item.status === 'done' }">
            <IconSymbol :name="item.status === 'done' ? 'success' : 'work'" :size="21" />
          </span>
          <div class="grow">
            <div class="work-title-row">
              <h3>{{ item.title }}</h3>
              <span class="badge" :class="item.status === 'done' ? 'badge-success' : 'badge-info'">
                {{ item.status === 'done' ? 'Completed' : 'In progress' }}
              </span>
            </div>
            <div class="work-meta">
              <span><IconSymbol name="assigned" :size="14" /> {{ item.vendor }}</span>
              <span>Due {{ item.due }}</span>
            </div>
          </div>
        </div>

        <div class="progress-block">
          <div class="progress-label">
            <span>{{ item.progress }}% complete</span>
            <span>{{ item.status === 'done' ? 'Ready for records' : 'Needs follow-up' }}</span>
          </div>
          <div
            class="progress"
            role="progressbar"
            :aria-label="`${item.title} progress`"
            :aria-valuemin="0"
            :aria-valuemax="100"
            :aria-valuenow="item.progress"
          >
            <span :style="{ width: `${item.progress}%` }"></span>
          </div>
        </div>

        <div v-if="canEdit" class="step-control" aria-label="Update work progress">
          <button
            v-for="step in steps"
            :key="step"
            class="step"
            type="button"
            :class="{ active: item.progress === step }"
            :aria-pressed="item.progress === step"
            @click="updateProgress(item, step)"
          >
            {{ step }}%
          </button>
        </div>
      </article>
    </section>
  </div>
</template>

<style scoped>
.work-page {
  display: grid;
  gap: 16px;
}

.work-hero {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.work-pill,
.notice-strip,
.work-top,
.work-meta,
.progress-label,
.step-control {
  display: flex;
  align-items: center;
  gap: 8px;
}

.work-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.work-hero h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.work-hero p,
.work-stats span,
.work-meta,
.progress-label {
  margin: 0;
  color: var(--c-text-soft);
}

.work-hero p {
  margin-top: 6px;
  max-width: 62ch;
}

.work-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.work-stats div {
  min-height: 86px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.work-stats span,
.work-meta,
.progress-label {
  font-size: 0.84rem;
}

.work-stats strong {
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

.work-list {
  display: grid;
  gap: 12px;
}

.work-card {
  display: grid;
  gap: 14px;
  border: 1px solid var(--c-border);
  border-radius: 16px;
  padding: 16px;
  background: var(--c-surface);
  box-shadow: var(--shadow-sm);
}

.work-card.completed {
  background: linear-gradient(135deg, var(--c-success-soft), #fff 70%);
}

.work-top {
  align-items: flex-start;
}

.work-title-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.work-title-row h3 {
  font-size: 1.02rem;
}

.work-meta {
  flex-wrap: wrap;
  margin-top: 7px;
}

.icon-circle.completed {
  background: var(--c-success-soft);
  color: var(--c-success);
}

.progress-block {
  display: grid;
  gap: 7px;
}

.progress-label {
  justify-content: space-between;
}

.progress {
  height: 10px;
}

.step-control {
  flex-wrap: wrap;
}

.step {
  min-width: 50px;
  min-height: 44px;
  padding: 6px 8px;
  border: 1px solid var(--c-border);
  border-radius: 10px;
  background: #fff;
  color: var(--c-text-soft);
  font-size: 0.78rem;
  font-weight: 750;
}

.step.active {
  border-color: var(--c-primary);
  background: var(--c-primary);
  color: #fff;
}

@media (min-width: 760px) {
  .work-hero {
    grid-template-columns: 1fr 280px;
    align-items: center;
  }
}

@media (max-width: 640px) {
  .work-top,
  .work-title-row,
  .progress-label {
    flex-wrap: wrap;
  }
}
</style>
