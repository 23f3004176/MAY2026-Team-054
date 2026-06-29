<script setup>
import { useDataStore } from '@/stores/data'
import { useAuthStore } from '@/stores/auth'
import { computed } from 'vue'
import { ROLES } from '@/config/roles'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const auth = useAuthStore()
const canEdit = computed(() => auth.role === ROLES.SECRETARY)
const steps = [0, 25, 50, 75, 100]
</script>

<template>
  <div>
    <PageHeader title="Work Tracking" sub="Ongoing maintenance & projects" />

    <div class="list">
      <div v-for="w in data.workItems" :key="w.id" class="card mb-16">
        <div class="row-between">
          <strong>{{ w.title }}</strong>
          <span class="badge" :class="w.status === 'done' ? 'badge-success' : 'badge-info'">{{ w.status === 'done' ? 'Completed' : 'In progress' }}</span>
        </div>
        <div class="faint mt-8 vendor-row"><IconSymbol name="assigned" :size="15" /> {{ w.vendor }} · due {{ w.due }}</div>
        <div class="progress mt-16"><span :style="{ width: w.progress + '%' }"></span></div>
        <div class="row-between mt-8">
          <span class="muted" style="font-size:0.82rem">{{ w.progress }}% complete</span>
          <div v-if="canEdit" class="row" style="gap:4px">
            <button v-for="s in steps" :key="s" class="step" :class="{ active: w.progress === s }" @click="data.updateWorkProgress(w.id, s)">{{ s }}</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.step { width: 34px; padding: 4px 0; border: 1px solid var(--c-border); background: #fff; border-radius: 8px; font-size: 0.74rem; font-weight: 600; color: var(--c-text-soft); }
.step.active { background: var(--c-primary); color: #fff; border-color: var(--c-primary); }
.vendor-row { display: flex; align-items: center; gap: 6px; font-size: 0.78rem; }
</style>
