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

// Word wrappers keep letter-level animation from wrapping mid-word, and the
// spaces between them are real text nodes so line breaks land where they
// would in ordinary prose.
const words = computed(() => {
  if (!props.text) return []
  return props.text.split(' ').map((word) => (
    props.animateBy === 'letters' ? Array.from(word) : [word]
  ))
})

const segments = computed(() => words.value.flat())

const yOffset = computed(() => (props.direction === 'bottom' ? '18px' : '-18px'))

const segmentOffsets = computed(() => {
  let running = 0
  return words.value.map((word) => {
    const start = running
    running += word.length
    return start
  })
})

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
    <template v-for="(word, wordIndex) in words" :key="`w-${wordIndex}`">
      <span class="blur-text__word" aria-hidden="true">
        <span
          v-for="(segment, index) in word"
          :key="`${segment}-${index}`"
          class="blur-text__segment"
          :style="{
            '--bt-delay': `${(segmentOffsets[wordIndex] + index) * delay}ms`,
            '--bt-duration': `${stepDuration}s`,
            '--bt-y': yOffset,
          }"
        >{{ segment }}</span>
      </span><template v-if="wordIndex < words.length - 1">{{ ' ' }}</template>
    </template>
  </component>
</template>

<style scoped>
.blur-text {
  display: block;
}

.blur-text__word {
  display: inline-block;
  white-space: nowrap;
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
