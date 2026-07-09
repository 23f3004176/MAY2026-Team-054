<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

defineOptions({ inheritAttrs: false })

gsap.registerPlugin(ScrollTrigger)

const props = defineProps({
  as: { type: String, default: 'h2' },
  text: { type: String, default: '' },
  animationDuration: { type: Number, default: 0.82 },
  ease: { type: String, default: 'back.out(1.6)' },
  scrollStart: { type: String, default: 'top 90%' },
  scrollEnd: { type: String, default: 'bottom 72%' },
  stagger: { type: Number, default: 0.018 },
})

const root = ref(null)
let tween

const chars = computed(() => props.text.split(''))

function killTween() {
  tween?.scrollTrigger?.kill()
  tween?.kill()
  tween = null
}

async function setupTween() {
  await nextTick()
  killTween()

  if (!root.value) return
  const charEls = root.value.querySelectorAll('.scroll-float__char')
  if (!charEls.length) return

  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (prefersReducedMotion) {
    gsap.set(charEls, { opacity: 1, yPercent: 0, scaleY: 1, scaleX: 1, clearProps: 'transform' })
    return
  }

  tween = gsap.fromTo(charEls, {
    opacity: 0,
    yPercent: 105,
    scaleY: 1.65,
    scaleX: 0.82,
    transformOrigin: '50% 0%',
  }, {
    opacity: 1,
    yPercent: 0,
    scaleY: 1,
    scaleX: 1,
    duration: props.animationDuration,
    ease: props.ease,
    stagger: props.stagger,
    scrollTrigger: {
      trigger: root.value,
      start: props.scrollStart,
      end: props.scrollEnd,
      scrub: true,
    },
  })
}

onMounted(setupTween)
onBeforeUnmount(killTween)
</script>

<template>
  <component :is="as" ref="root" class="scroll-float" :aria-label="text" v-bind="$attrs">
    <span class="scroll-float__text" aria-hidden="true">
      <span
        v-for="(char, index) in chars"
        :key="`${char}-${index}`"
        class="scroll-float__char"
      >
        {{ char === ' ' ? '\u00A0' : char }}
      </span>
    </span>
  </component>
</template>

<style scoped>
.scroll-float {
  overflow: hidden;
}

.scroll-float__text {
  display: inline-block;
  line-height: inherit;
}

.scroll-float__char {
  display: inline-block;
  will-change: transform, opacity;
}

@media (prefers-reduced-motion: reduce) {
  .scroll-float__char {
    opacity: 1 !important;
    transform: none !important;
    will-change: auto;
  }
}
</style>
