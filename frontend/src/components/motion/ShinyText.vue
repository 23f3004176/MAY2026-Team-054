<script setup>
import { computed } from 'vue'

const props = defineProps({
  text: { type: String, required: true },
  color: { type: String, default: '#b5b5b5' },
  shineColor: { type: String, default: '#ffffff' },
  speed: { type: Number, default: 2 },
  delay: { type: Number, default: 0 },
  spread: { type: Number, default: 120 },
  direction: { type: String, default: 'left' },
  yoyo: { type: Boolean, default: false },
  pauseOnHover: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
})

const styleVars = computed(() => ({
  '--st-color': props.color,
  '--st-shine': props.shineColor,
  '--st-speed': `${props.speed}s`,
  '--st-delay': `${props.delay}s`,
  '--st-spread': `${props.spread}deg`,
  '--st-direction': props.direction === 'right' ? 'reverse' : 'normal',
  '--st-fill-mode': props.delay > 0 ? 'both' : 'none',
}))
</script>

<template>
  <span
    class="shiny-text"
    :class="{
      'shiny-text--disabled': disabled,
      'shiny-text--pause': pauseOnHover,
      'shiny-text--yoyo': yoyo,
    }"
    :style="styleVars"
  >
    {{ text }}
  </span>
</template>

<style scoped>
.shiny-text {
  display: inline-block;
  color: var(--st-color);
  background-image:
    linear-gradient(
      var(--st-spread),
      var(--st-color) 0%,
      var(--st-color) 34%,
      var(--st-shine) 50%,
      var(--st-color) 66%,
      var(--st-color) 100%
    );
  background-size: 220% auto;
  background-position: 150% center;
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: shiny-text var(--st-speed) ease-in-out var(--st-delay) infinite;
  animation-direction: var(--st-direction);
  animation-fill-mode: var(--st-fill-mode);
}

.shiny-text--yoyo {
  animation-direction: alternate;
}

.shiny-text--pause:hover {
  animation-play-state: paused;
}

.shiny-text--disabled {
  background: none;
  -webkit-text-fill-color: currentColor;
  animation: none;
}

@keyframes shiny-text {
  from { background-position: 150% center; }
  to { background-position: -50% center; }
}

@media (prefers-reduced-motion: reduce) {
  .shiny-text {
    background: none;
    -webkit-text-fill-color: currentColor;
    animation: none;
  }
}
</style>
