<script setup>
import { useAuthStore } from '@/stores/auth'
import AppLayout from '@/components/AppLayout.vue'
import { computed } from 'vue'

const auth = useAuthStore()
const showLayout = computed(() => auth.isAuthenticated)
</script>

<template>
  <AppLayout v-if="showLayout">
    <router-view v-slot="{ Component, route }">
      <transition name="route-shift" mode="out-in">
        <component :is="Component" :key="route.fullPath" />
      </transition>
    </router-view>
  </AppLayout>
  <router-view v-else v-slot="{ Component, route }">
    <transition name="route-shift" mode="out-in">
      <component :is="Component" :key="route.fullPath" />
    </transition>
  </router-view>
</template>
