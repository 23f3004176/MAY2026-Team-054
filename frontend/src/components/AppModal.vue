<script setup>
import IconSymbol from '@/components/IconSymbol.vue'

defineProps({ title: String })
const emit = defineEmits(['close'])
const titleId = `modal-title-${Math.random().toString(36).slice(2)}`
</script>

<template>
  <teleport to="body">
    <transition name="modal">
      <div class="modal-scrim" role="dialog" aria-modal="true" :aria-labelledby="titleId" @click.self="emit('close')">
        <div class="modal">
          <div class="row-between mb-16">
            <h3 :id="titleId" class="card-title">{{ title }}</h3>
            <button class="icon-btn" @click="emit('close')" aria-label="Close dialog">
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
.modal { background: #fff; width: 100%; max-width: 520px; border-radius: 20px 20px 0 0; padding: 20px; max-height: 90vh; overflow-y: auto; box-shadow: var(--shadow-lg); }
.icon-btn { min-width: 44px; min-height: 44px; display: inline-flex; align-items: center; justify-content: center; background: transparent; border: none; border-radius: 10px; cursor: pointer; color: var(--c-text-soft); }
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
  .modal { border-radius: 18px; }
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
