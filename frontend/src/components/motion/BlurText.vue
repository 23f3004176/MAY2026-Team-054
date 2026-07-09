<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

defineOptions({ inheritAttrs: false })

const props = defineProps({
  as: { type: String, default: 'p' },
  text: { type: String, default: '' },
  animateBy: { type: String, default: 'words' },
  direction: { type: String, default: 'top' },
  delay: { type: Number, default: 90 },
  stepDuration: { type: Number, default: 0.35 },
  threshold: { type: Number, default: 0.1 },
  rootMargin: { type: String, default: '0px' },
})

const emit = defineEmits(['complete'])
const root = ref(null)
const inView = ref(false)
let observer
let completionTimer

const segments = computed(() => {
  if (!props.text) return []
  if (props.animateBy === 'letters') return props.text.split('')
  return props.text.split(' ')
})

const yOffset = computed(() => (props.direction === 'bottom' ? '18px' : '-18px'))

function finishAfterAnimation() {
  window.clearTimeout(completionTimer)
  completionTimer = window.setTimeout(
    () => emit('complete'),
    segments.value.length * props.delay + props.stepDuration * 1000,
  )
}

onMounted(() => {
  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (prefersReducedMotion || !root.value || !('IntersectionObserver' in window)) {
    inView.value = true
    emit('complete')
    return
  }

  observer = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) return
    inView.value = true
    finishAfterAnimation()
    observer?.unobserve(root.value)
  }, {
    threshold: props.threshold,
    rootMargin: props.rootMargin,
  })

  observer.observe(root.value)
})

onBeforeUnmount(() => {
  observer?.disconnect()
  window.clearTimeout(completionTimer)
})
</script>

<template>
  <component
    :is="as"
    ref="root"
    class="blur-text"
    :class="{ 'is-visible': inView }"
    :aria-label="text"
    v-bind="$attrs"
  >
    <span
      v-for="(segment, index) in segments"
      :key="`${segment}-${index}`"
      class="blur-text__segment"
      :style="{
        '--bt-delay': `${index * delay}ms`,
        '--bt-duration': `${stepDuration}s`,
        '--bt-y': yOffset,
      }"
      aria-hidden="true"
    >
      {{ segment === ' ' ? '\u00A0' : segment }}<template v-if="animateBy === 'words' && index < segments.length - 1">&nbsp;</template>
    </span>
  </component>
</template>

<style scoped>
.blur-text {
  display: flex;
  flex-wrap: wrap;
}

.blur-text__segment {
  display: inline-block;
  opacity: 0;
  filter: blur(9px);
  transform: translateY(var(--bt-y));
}

.is-visible .blur-text__segment {
  animation: blur-text-in var(--bt-duration) ease-out var(--bt-delay) both;
}

@keyframes blur-text-in {
  55% {
    opacity: 0.72;
    filter: blur(4px);
    transform: translateY(calc(var(--bt-y) * -0.18));
  }
  100% {
    opacity: 1;
    filter: blur(0);
    transform: translateY(0);
  }
}

@media (prefers-reduced-motion: reduce) {
  .blur-text__segment {
    opacity: 1;
    filter: none;
    transform: none;
    animation: none !important;
  }
}
</style>
