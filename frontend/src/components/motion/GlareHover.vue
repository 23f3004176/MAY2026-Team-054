<script setup>
import { computed } from 'vue'

defineOptions({ inheritAttrs: false })

const props = defineProps({
  as: { type: String, default: 'div' },
  width: { type: String, default: '100%' },
  height: { type: String, default: 'auto' },
  background: { type: String, default: 'transparent' },
  borderRadius: { type: String, default: '14px' },
  borderColor: { type: String, default: 'var(--c-border)' },
  glareColor: { type: String, default: '#ffffff' },
  glareOpacity: { type: Number, default: 0.34 },
  glareAngle: { type: Number, default: -35 },
  glareSize: { type: Number, default: 260 },
  transitionDuration: { type: Number, default: 650 },
  playOnce: { type: Boolean, default: false },
})

function toRgba(color, opacity) {
  const hex = color.replace('#', '')
  if (/^[0-9A-Fa-f]{6}$/.test(hex)) {
    const r = parseInt(hex.slice(0, 2), 16)
    const g = parseInt(hex.slice(2, 4), 16)
    const b = parseInt(hex.slice(4, 6), 16)
    return `rgba(${r}, ${g}, ${b}, ${opacity})`
  }
  if (/^[0-9A-Fa-f]{3}$/.test(hex)) {
    const r = parseInt(hex[0] + hex[0], 16)
    const g = parseInt(hex[1] + hex[1], 16)
    const b = parseInt(hex[2] + hex[2], 16)
    return `rgba(${r}, ${g}, ${b}, ${opacity})`
  }
  return color
}

const styleVars = computed(() => ({
  '--gh-width': props.width,
  '--gh-height': props.height,
  '--gh-bg': props.background,
  '--gh-br': props.borderRadius,
  '--gh-angle': `${props.glareAngle}deg`,
  '--gh-duration': `${props.transitionDuration}ms`,
  '--gh-size': `${props.glareSize}%`,
  '--gh-rgba': toRgba(props.glareColor, props.glareOpacity),
  '--gh-border': props.borderColor,
}))
</script>

<template>
  <component
    :is="as"
    class="glare-hover"
    :class="{ 'glare-hover--play-once': playOnce }"
    :style="styleVars"
    v-bind="$attrs"
  >
    <slot />
  </component>
</template>

<style scoped>
.glare-hover {
  width: var(--gh-width);
  height: var(--gh-height);
  position: relative;
  overflow: hidden;
  isolation: isolate;
  border: 1px solid var(--gh-border);
  border-radius: var(--gh-br);
  background: var(--gh-bg);
}

.glare-hover::before {
  content: '';
  position: absolute;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  background:
    linear-gradient(
      var(--gh-angle),
      hsla(0, 0%, 0%, 0) 58%,
      var(--gh-rgba) 70%,
      hsla(0, 0%, 0%, 0) 82%,
      hsla(0, 0%, 0%, 0) 100%
    );
  background-repeat: no-repeat;
  background-size: var(--gh-size) var(--gh-size);
  background-position: -120% -120%;
  transition: background-position var(--gh-duration) ease;
}

.glare-hover :slotted(*) {
  position: relative;
  z-index: 1;
}

@media (hover: hover) {
  .glare-hover:hover::before {
    background-position: 120% 120%;
  }

  .glare-hover--play-once::before {
    transition: none;
  }

  .glare-hover--play-once:hover::before {
    transition: background-position var(--gh-duration) ease;
    background-position: 120% 120%;
  }
}

@media (prefers-reduced-motion: reduce) {
  .glare-hover::before {
    display: none;
  }
}
</style>
