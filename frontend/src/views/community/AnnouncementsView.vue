<script setup>
import { ref, computed } from 'vue'
import { useDataStore } from '@/stores/data'
import { useAuthStore } from '@/stores/auth'
import { ROLES } from '@/config/roles'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const auth = useAuthStore()
const canPost = computed(() => auth.role === ROLES.SECRETARY || auth.role === ROLES.COMMITTEE)
const showAdd = ref(false)
const form = ref({ title: '', body: '' })

const sorted = computed(() => [...data.announcements].sort((a, b) => (b.pinned - a.pinned)))

function post() {
  if (!form.value.title) return
  data.addAnnouncement({ ...form.value })
  form.value = { title: '', body: '' }
  showAdd.value = false
}
</script>

<template>
  <div>
    <PageHeader title="Announcements" sub="Society-wide updates & notices">
      <template #actions>
        <button v-if="canPost" class="btn btn-primary" @click="showAdd = true">+ Post</button>
      </template>
    </PageHeader>

    <div class="list">
      <div v-for="a in sorted" :key="a.id" class="card mb-8" :class="{ pinned: a.pinned }">
        <div class="row-between">
          <strong>{{ a.title }}</strong>
          <span v-if="a.pinned" class="badge badge-warn"><IconSymbol name="pin" :size="13" /> Pinned</span>
        </div>
        <p class="muted mt-8" style="font-size:0.9rem">{{ a.body }}</p>
        <div class="faint mt-8" style="font-size:0.76rem">{{ a.date }} · {{ a.author }}</div>
      </div>
    </div>

    <AppModal v-if="showAdd" title="Post announcement" @close="showAdd = false">
      <div class="field"><label>Title</label><input class="input" v-model="form.title" /></div>
      <div class="field"><label>Message</label><textarea class="textarea" v-model="form.body"></textarea></div>
      <button class="btn btn-primary btn-block" @click="post">Publish to all residents</button>
    </AppModal>
  </div>
</template>

<style scoped>
.pinned { border-color: var(--c-warn); background: var(--c-warn-soft); }
</style>
