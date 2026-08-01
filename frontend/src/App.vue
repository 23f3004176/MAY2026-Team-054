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
  <div v-if="!auth.bootstrapped && !route.meta.public" class="app-bootstrap" role="status">
    <div class="card">
      <strong>Opening Habitia</strong>
      <span>Checking your secure session...</span>
    </div>
  </div>
  <AppLayout v-else-if="showLayout">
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
