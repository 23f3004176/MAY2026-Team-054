<script setup>
defineProps({ title: String, sub: String })
</script>

<template>
  <div class="row-between mb-16 wrap">
    <div>
      <h1 class="page-title">{{ title }}</h1>
      <p v-if="sub" class="page-sub">{{ sub }}</p>
    </div>
    <slot name="actions" />
  </div>
</template>
