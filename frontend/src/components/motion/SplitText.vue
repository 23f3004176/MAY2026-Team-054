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

const splitByWordOnly = computed(() =>
  props.splitType.includes('words') && !props.splitType.includes('chars'))

// Words stay whole: each word is one nowrap wrapper holding its animated
// segments, so a line can only break on the real spaces rendered between
// wrappers. Splitting straight to characters lets the browser wrap
// mid-word ("Society wor / kspaces"). Split on the literal space only —
// \s would also match the NBSP authors use to glue two words together.
const words = computed(() => {
  if (!props.text) return []
  return props.text.split(' ').map((word) => (
    splitByWordOnly.value ? [word] : Array.from(word)
  ))
})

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
    <template v-for="(word, wordIndex) in words" :key="`w-${wordIndex}`">
      <span class="split-text__word" aria-hidden="true">
        <span
          v-for="(segment, index) in word"
          :key="`${segment}-${index}`"
          class="split-text__segment"
        >{{ segment }}</span>
      </span><template v-if="wordIndex < words.length - 1">{{ ' ' }}</template>
    </template>
  </component>
</template>

<style scoped>
.split-text {
  display: inline-block;
  overflow: hidden;
  white-space: normal;
  word-wrap: break-word;
}

.split-text__word {
  display: inline-block;
  white-space: nowrap;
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
