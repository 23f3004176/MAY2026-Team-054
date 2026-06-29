<script setup>
import { ref, computed } from 'vue'
import { useDataStore } from '@/stores/data'
import { inr } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const showAdd = ref(false)
const filter = ref('All')
const categories = ['All', 'Maintenance', 'Salaries', 'Utilities', 'Repairs', 'Events']

const form = ref({ title: '', category: 'Maintenance', vendor: '', amount: null })

const filtered = computed(() =>
  filter.value === 'All' ? data.expenses : data.expenses.filter((e) => e.category === filter.value))

function submit() {
  if (!form.value.title || !form.value.amount) return
  data.addExpense({ ...form.value, amount: Number(form.value.amount), aiCategorized: false })
  form.value = { title: '', category: 'Maintenance', vendor: '', amount: null }
  showAdd.value = false
}
</script>

<template>
  <div>
    <PageHeader title="Expenses" sub="Record & track society expenses">
      <template #actions>
        <button class="btn btn-primary" @click="showAdd = true">+ Add expense</button>
      </template>
    </PageHeader>

    <div class="tabs mb-16">
      <button v-for="c in categories" :key="c" class="tab" :class="{ active: filter === c }" @click="filter = c">{{ c }}</button>
    </div>

    <div class="card card-pad-0">
      <ul class="list">
        <li v-for="e in filtered" :key="e.id" class="list-row">
          <span class="icon-circle"><IconSymbol name="expense" :size="21" /></span>
          <div class="grow">
            <div style="font-weight:600">{{ e.title }}</div>
            <div class="faint" style="font-size:0.78rem">
              {{ e.vendor }} · {{ e.date }}
              <span v-if="e.aiCategorized" class="badge badge-info" style="margin-left:4px"><IconSymbol name="assistant" :size="13" /> AI</span>
              <span v-if="e.flagged" class="badge badge-danger" style="margin-left:4px"><IconSymbol name="error" :size="13" /> Flagged</span>
            </div>
          </div>
          <div style="text-align:right">
            <strong>{{ inr(e.amount) }}</strong>
            <div class="faint" style="font-size:0.74rem">{{ e.category }}</div>
          </div>
        </li>
      </ul>
    </div>

    <AppModal v-if="showAdd" title="Record expense" @close="showAdd = false">
      <div class="field"><label>Title</label><input class="input" v-model="form.title" placeholder="e.g. Lift repair" /></div>
      <div class="field"><label>Category</label>
        <select class="select" v-model="form.category">
          <option v-for="c in categories.slice(1)" :key="c">{{ c }}</option>
        </select>
      </div>
      <div class="field"><label>Vendor</label><input class="input" v-model="form.vendor" placeholder="Vendor name" /></div>
      <div class="field"><label>Amount (₹)</label><input class="input" type="number" v-model="form.amount" placeholder="0" /></div>
      <button class="btn btn-primary btn-block" @click="submit">Save expense</button>
    </AppModal>
  </div>
</template>
