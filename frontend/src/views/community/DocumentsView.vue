<script setup>
import { ref, computed } from 'vue'
import { useDataStore } from '@/stores/data'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const filter = ref('All')
const cats = computed(() => ['All', ...new Set(data.documents.map((d) => d.category))])
const list = computed(() => filter.value === 'All' ? data.documents : data.documents.filter((d) => d.category === filter.value))
</script>

<template>
  <div>
    <PageHeader title="Documents" sub="Official society documents & reports" />

    <div class="tabs mb-16">
      <button v-for="c in cats" :key="c" class="tab" :class="{ active: filter === c }" @click="filter = c">{{ c }}</button>
    </div>

    <div class="card card-pad-0">
      <ul class="list">
        <li v-for="d in list" :key="d.id" class="list-row">
          <span class="icon-circle"><IconSymbol name="document" :size="21" /></span>
          <div class="grow">
            <div style="font-weight:600">{{ d.name }}</div>
            <div class="faint" style="font-size:0.78rem">{{ d.category }} · {{ d.size }} · {{ d.date }}</div>
          </div>
          <button class="btn btn-sm" @click="$event.preventDefault()"><IconSymbol name="download" :size="15" /> Download</button>
        </li>
      </ul>
    </div>
  </div>
</template>
