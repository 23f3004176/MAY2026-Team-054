<script setup>
import { ref, computed } from 'vue'
import { useDataStore } from '@/stores/data'
import { useAuthStore } from '@/stores/auth'
import { ROLES } from '@/config/roles'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'

const data = useDataStore()
const auth = useAuthStore()
const canCreate = computed(() => auth.role === ROLES.COMMITTEE || auth.role === ROLES.SECRETARY)
const showAdd = ref(false)
const form = ref({ question: '', closes: '', options: ['', ''] })

function total(p) { return p.options.reduce((a, o) => a + o.votes, 0) }
function pct(p, o) { const t = total(p); return t ? Math.round((o.votes / t) * 100) : 0 }
function addOption() { form.value.options.push('') }
function create() {
  const opts = form.value.options.map((o) => o.trim()).filter(Boolean)
  if (!form.value.question || opts.length < 2) return
  data.addPoll({ question: form.value.question, closes: form.value.closes, options: opts })
  form.value = { question: '', closes: '', options: ['', ''] }
  showAdd.value = false
}
</script>

<template>
  <div>
    <PageHeader title="Polls & Voting" sub="Transparent community decision-making">
      <template #actions>
        <button v-if="canCreate" class="btn btn-primary" @click="showAdd = true">+ New poll</button>
      </template>
    </PageHeader>

    <div class="list">
      <div v-for="p in data.polls" :key="p.id" class="card mb-16">
        <div class="row-between mb-8">
          <strong>{{ p.question }}</strong>
          <span class="badge" :class="p.status === 'open' ? 'badge-success' : 'badge-muted'">{{ p.status }}</span>
        </div>
        <div class="faint mb-16" style="font-size:0.78rem">{{ total(p) }} votes · closes {{ p.closes }}</div>

        <div v-for="(o, i) in p.options" :key="i" class="opt"
          :class="{ clickable: !p.voted && p.status === 'open' }"
          @click="(!p.voted && p.status === 'open') && data.votePoll(p.id, i)">
          <div class="opt-bar" :style="{ width: pct(p, o) + '%' }"></div>
          <div class="opt-content">
            <span>{{ o.text }}</span>
            <span class="muted">{{ pct(p, o) }}%</span>
          </div>
        </div>

        <p v-if="p.voted" class="badge badge-success mt-8">✓ You voted</p>
        <p v-else-if="p.status === 'open'" class="faint mt-8" style="font-size:0.78rem">Tap an option to cast your vote</p>
      </div>
    </div>

    <AppModal v-if="showAdd" title="Create a poll" @close="showAdd = false">
      <div class="field"><label>Question</label><input class="input" v-model="form.question" /></div>
      <div class="field"><label>Closes on</label><input class="input" type="date" v-model="form.closes" /></div>
      <label style="font-size:0.82rem;font-weight:600;color:var(--c-text-soft)">Options</label>
      <input v-for="(o, i) in form.options" :key="i" class="input mt-8" v-model="form.options[i]" :placeholder="`Option ${i + 1}`" />
      <button class="btn btn-ghost btn-sm mt-8 mb-16" @click="addOption">+ Add option</button>
      <button class="btn btn-primary btn-block" @click="create">Launch poll</button>
    </AppModal>
  </div>
</template>

<style scoped>
.opt { position: relative; border: 1px solid var(--c-border); border-radius: 10px; padding: 11px 13px; margin-bottom: 8px; overflow: hidden; }
.opt.clickable { cursor: pointer; }
.opt.clickable:hover { border-color: var(--c-primary); }
.opt-bar { position: absolute; inset: 0 auto 0 0; background: var(--c-primary-soft); transition: width .4s; }
.opt-content { position: relative; display: flex; justify-content: space-between; font-weight: 600; }
</style>
