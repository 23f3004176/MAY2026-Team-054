<script setup>
import { useAuthStore } from '@/stores/auth'
import AppLayout from '@/components/AppLayout.vue'
import { computed } from 'vue'

const auth = useAuthStore()
const showLayout = computed(() => auth.isAuthenticated)
</script>

<template>
  <AppLayout v-if="showLayout">
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>
  </AppLayout>
  <router-view v-else />
</template>
