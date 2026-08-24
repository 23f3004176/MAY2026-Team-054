<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import IconSymbol from '@/components/IconSymbol.vue'

defineProps({ title: String })
const emit = defineEmits(['close'])
const titleId = `modal-title-${Math.random().toString(36).slice(2)}`

const FOCUSABLE = [
  'a[href]', 'button:not([disabled])', 'input:not([disabled])',
  'select:not([disabled])', 'textarea:not([disabled])', '[tabindex]:not([tabindex="-1"])',
].join(', ')

const dialog = ref(null)
let previouslyFocused = null

function focusableItems() {
  if (!dialog.value) return []
  return [...dialog.value.querySelectorAll(FOCUSABLE)].filter((el) => el.offsetParent !== null)
}

// Escape closes and Tab cycles inside the dialog: without this the sheet
// trapped nothing and keyboard focus wandered onto the page behind it.
function onKeydown(event) {
  if (event.key === 'Escape') {
    emit('close')
    return
  }
  if (event.key !== 'Tab') return

  const items = focusableItems()
  if (!items.length) return

  const first = items[0]
  const last = items[items.length - 1]
  const active = document.activeElement
  const outside = !dialog.value?.contains(active)

  if (event.shiftKey && (active === first || outside)) {
    last.focus()
    event.preventDefault()
  } else if (!event.shiftKey && (active === last || outside)) {
    first.focus()
    event.preventDefault()
  }
}

onMounted(async () => {
  previouslyFocused = document.activeElement
  document.addEventListener('keydown', onKeydown)
  await nextTick()
  ;(focusableItems()[0] || dialog.value)?.focus()
})

onBeforeUnmount(() => {
  document.removeEventListener('keydown', onKeydown)
  previouslyFocused?.focus?.()
})
</script>

<template>
  <teleport to="body">
    <transition name="modal">
      <div class="modal-scrim" @click.self="emit('close')">
        <div
          ref="dialog"
          class="modal"
          role="dialog"
          aria-modal="true"
          :aria-labelledby="titleId"
          tabindex="-1"
        >
          <div class="row-between mb-16">
            <h3 :id="titleId" class="card-title">{{ title }}</h3>
            <button type="button" class="icon-btn" @click="emit('close')" aria-label="Close dialog">
              <IconSymbol name="close" :size="20" />
            </button>
          </div>
          <slot />
        </div>
      </div>
    </transition>
  </teleport>
</template>

<style scoped>
.modal-scrim { position: fixed; inset: 0; background: rgba(15,18,40,0.5); z-index: 100; display: flex; align-items: flex-end; justify-content: center; padding: 0; }
.modal:focus { outline: none; }
.modal { background: var(--c-surface); width: 100%; max-width: 520px; border-radius: var(--radius-lg) var(--radius-lg) 0 0; padding: 20px; max-height: 90vh; overflow-y: auto; box-shadow: var(--shadow-lg); }
.icon-btn { min-width: 44px; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; background: transparent; border: none; border-radius: var(--radius-sm); cursor: pointer; color: var(--c-text-soft); }
.icon-btn:hover { background: var(--c-bg); color: var(--c-text); }
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.18s ease;
}
.modal-enter-active .modal,
.modal-leave-active .modal {
  transition: transform 0.2s ease, opacity 0.18s ease;
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
.modal-enter-from .modal,
.modal-leave-to .modal {
  transform: translateY(18px);
  opacity: 0.72;
}
@media (min-width: 720px) {
  .modal-scrim { align-items: center; padding: 20px; }
  .modal { border-radius: var(--radius-lg); }
}
@media (prefers-reduced-motion: reduce) {
  .modal-enter-active,
  .modal-leave-active,
  .modal-enter-active .modal,
  .modal-leave-active .modal {
    transition: none;
  }
}
</style>
