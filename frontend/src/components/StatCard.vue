<script setup>
import IconSymbol from '@/components/IconSymbol.vue'

defineProps({
  icon: String,
  label: String,
  value: [String, Number],
  sub: String,
  tone: { type: String, default: 'primary' },
})
</script>

<template>
  <div class="card stat" :class="`tone-${tone}`">
    <div class="stat-ico">
      <IconSymbol :name="icon" :size="22" />
    </div>
    <div class="grow">
      <div class="stat-value">{{ value }}</div>
      <div class="stat-label">{{ label }}</div>
      <div v-if="sub" class="stat-sub">{{ sub }}</div>
    </div>
  </div>
</template>

<style scoped>
.stat { display: flex; align-items: flex-start; gap: 12px; }
.stat-ico { width: 44px; height: 44px; border-radius: var(--radius-sm); display: grid; place-items: center; flex: none; background: var(--c-primary-soft); color: var(--c-primary); }
.stat-value { font-size: 1.4rem; font-weight: 800; line-height: 1.1; }
.stat-label { font-size: 0.82rem; color: var(--c-text-soft); margin-top: 2px; }
.stat-sub { font-size: 0.74rem; color: var(--c-text-faint); margin-top: 4px; }
.tone-success .stat-ico { background: var(--c-success-soft); }
.tone-warn .stat-ico { background: var(--c-warn-soft); }
.tone-danger .stat-ico { background: var(--c-danger-soft); }
.tone-info .stat-ico { background: var(--c-info-soft); }
</style>
