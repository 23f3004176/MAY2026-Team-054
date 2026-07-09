<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { gsap } from 'gsap'

defineOptions({ inheritAttrs: false })

const props = defineProps({
  tag: { type: String, default: 'p' },
  text: { type: String, default: '' },
  delay: { type: Number, default: 45 },
  duration: { type: Number, default: 0.62 },
  ease: { type: String, default: 'power3.out' },
  splitType: { type: String, default: 'chars' },
  from: { type: Object, default: () => ({ opacity: 0, y: 28 }) },
  to: { type: Object, default: () => ({ opacity: 1, y: 0 }) },
  threshold: { type: Number, default: 0.1 },
  rootMargin: { type: String, default: '-80px' },
  textAlign: { type: String, default: 'left' },
})

const emit = defineEmits(['complete'])
const root = ref(null)
let observer
let tween
let completed = false

const segments = computed(() => {
  if (!props.text) return []
  if (props.splitType.includes('words') && !props.splitType.includes('chars')) {
    return props.text.split(' ')
  }
  return props.text.split('')
})

const shouldAddWordSpace = computed(() =>
  props.splitType.includes('words') && !props.splitType.includes('chars'))

function killMotion() {
  observer?.disconnect()
  observer = null
  tween?.kill()
  tween = null
}

function runAnimation() {
  if (!root.value || completed) return

  const targets = root.value.querySelectorAll('.split-text__segment')
  if (!targets.length) return

  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (prefersReducedMotion) {
    gsap.set(targets, { opacity: 1, y: 0, clearProps: 'transform,filter' })
    completed = true
    emit('complete')
    return
  }

  tween = gsap.fromTo(targets, props.from, {
    ...props.to,
    duration: props.duration,
    ease: props.ease,
    stagger: props.delay / 1000,
    force3D: true,
    onComplete: () => {
      completed = true
      emit('complete')
    },
  })
}

async function setupObserver() {
  killMotion()
  completed = false
  await nextTick()

  if (!root.value || !('IntersectionObserver' in window)) {
    runAnimation()
    return
  }

  observer = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) return
    runAnimation()
    observer?.disconnect()
  }, {
    threshold: props.threshold,
    rootMargin: props.rootMargin,
  })

  observer.observe(root.value)
}

onMounted(async () => {
  if (document.fonts?.ready) await document.fonts.ready
  setupObserver()
})

watch(() => props.text, setupObserver)

onBeforeUnmount(killMotion)
</script>

<template>
  <component
    :is="tag"
    ref="root"
    class="split-text"
    :style="{ textAlign }"
    :aria-label="text"
    v-bind="$attrs"
  >
    <span
      v-for="(segment, index) in segments"
      :key="`${segment}-${index}`"
      class="split-text__segment"
      aria-hidden="true"
    >
      {{ segment === ' ' ? '\u00A0' : segment }}<template v-if="shouldAddWordSpace && index < segments.length - 1">&nbsp;</template>
    </span>
  </component>
</template>

<style scoped>
.split-text {
  display: inline-block;
  overflow: hidden;
  white-space: normal;
  word-wrap: break-word;
}

.split-text__segment {
  display: inline-block;
  will-change: transform, opacity;
}

@media (prefers-reduced-motion: reduce) {
  .split-text__segment {
    opacity: 1 !important;
    transform: none !important;
    will-change: auto;
  }
}
</style>
