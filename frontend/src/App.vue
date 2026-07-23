<script setup>
import { useAuthStore } from '@/stores/auth'
import AppLayout from '@/components/AppLayout.vue'
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const auth = useAuthStore()
const route = useRoute()
const showLayout = computed(() => auth.isAuthenticated && !route.meta.public)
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
