<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { useAuthStore } from '@/stores/auth'
import { ROLES } from '@/config/roles'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const auth = useAuthStore()
const pageRef = ref(null)
const canCreate = computed(() => [ROLES.COMMITTEE, ROLES.SECRETARY].includes(auth.role))
const showAdd = ref(false)
const form = ref({ question: '', closes: '', options: ['', ''] })
const touched = ref({ question: false, closes: false, options: false })
const voteNotice = ref('')
const createSuccess = ref('')
const busy = ref(false)

const openPolls = computed(() => data.polls.filter((poll) => poll.status === 'open'))
const closedPolls = computed(() => data.polls.filter((poll) => poll.status === 'closed'))
const formErrors = computed(() => {
  const options = form.value.options.map((option) => option.trim()).filter(Boolean)
  return {
    question: touched.value.question && !form.value.question.trim() ? 'Poll question is required.' : '',
    closes: touched.value.closes && !form.value.closes ? 'Choose a closing date.' : '',
    options: touched.value.options && options.length < 2 ? 'Add at least two voting options.' : '',
  }
})
const hasErrors = computed(() => Object.values(formErrors.value).some(Boolean))

function total(poll) {
  return poll.options.reduce((sum, option) => sum + option.votes, 0)
}

function pct(poll, option) {
  const voteTotal = total(poll)
  return voteTotal ? Math.round((option.votes / voteTotal) * 100) : 0
}

function addOption() {
  form.value.options.push('')
}

function removeOption(index) {
  if (form.value.options.length <= 2) return
  form.value.options.splice(index, 1)
}

function openCreate() {
  form.value = { question: '', closes: '', options: ['', ''] }
  touched.value = { question: false, closes: false, options: false }
  createSuccess.value = ''
  showAdd.value = true
}

async function vote(poll, option) {
  if (poll.voted || poll.status !== 'open') return
  await data.votePoll(poll.id, option.optionId)
  voteNotice.value = `Your vote was recorded for "${poll.question}".`
}

async function create() {
  touched.value = { question: true, closes: true, options: true }
  if (hasErrors.value) return

  const options = form.value.options.map((option) => option.trim()).filter(Boolean)
  busy.value = true
  try {
    await data.addPoll({
      question: form.value.question.trim(),
      closes: form.value.closes,
      options,
    })
    createSuccess.value = 'Poll launched for residents.'
    form.value = { question: '', closes: '', options: ['', ''] }
    touched.value = { question: false, closes: false, options: false }
  } finally {
    busy.value = false
  }
}

async function closePoll(poll) {
  await data.closePoll(poll.id)
  voteNotice.value = `"${poll.question}" is closed.`
}

onMounted(async () => {
  await data.loadCommunity().catch(() => {})
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

  gsap.from(pageRef.value?.querySelectorAll('[data-reveal]') || [], {
    y: 8,
    opacity: 0,
    duration: 0.2,
    ease: 'power2.out',
    stagger: 0.025,
  })
})
</script>

<template>
  <div class="polls-page" ref="pageRef">
    <PageHeader title="Polls & Voting" sub="Transparent community decisions with visible results.">
      <template #actions>
        <button v-if="canCreate" class="btn btn-primary" type="button" @click="openCreate">
          <IconSymbol name="poll" :size="17" />
          New poll
        </button>
      </template>
    </PageHeader>

    <section class="poll-hero" data-reveal>
      <div>
        <span class="poll-pill">
          <IconSymbol name="poll" :size="16" />
          Community voting
        </span>
        <h2>{{ openPolls.length }} open poll{{ openPolls.length === 1 ? '' : 's' }}</h2>
        <p>Residents can vote once, see confirmation, and understand results without spreadsheet-style noise.</p>
      </div>
      <div class="poll-stats" aria-label="Poll summary">
        <div>
          <span>Open</span>
          <strong>{{ openPolls.length }}</strong>
        </div>
        <div>
          <span>Closed</span>
          <strong>{{ closedPolls.length }}</strong>
        </div>
      </div>
    </section>

    <div v-if="voteNotice" class="notice-strip" role="status" data-reveal>
      <IconSymbol name="success" :size="18" />
      {{ voteNotice }}
    </div>

    <div v-if="data.errors.community" class="notice-strip error" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.community }}
    </div>

    <section v-if="data.polls.length" class="poll-list" data-reveal>
      <article v-for="poll in data.polls" :key="poll.id" class="poll-card">
        <div class="poll-top">
          <h3>{{ poll.question }}</h3>
          <span class="badge" :class="poll.status === 'open' ? 'badge-success' : 'badge-muted'">
            {{ poll.status === 'open' ? 'Open' : 'Closed' }}
          </span>
        </div>
        <div class="poll-meta">
          <span>{{ total(poll) }} votes</span>
          <span>Closes {{ poll.closes }}</span>
        </div>

        <div class="poll-options">
          <button
            v-for="(option, index) in poll.options"
            :key="option.text"
            class="poll-option"
            type="button"
            :disabled="poll.voted || poll.status !== 'open'"
            @click="vote(poll, option)"
          >
            <span
              class="option-fill"
              :style="{ width: `${pct(poll, option)}%` }"
              role="progressbar"
              :aria-valuemin="0"
              :aria-valuemax="100"
              :aria-valuenow="pct(poll, option)"
              :aria-label="`${option.text} has ${pct(poll, option)} percent of votes`"
            ></span>
            <span class="option-content">
              <strong>{{ option.text }}</strong>
              <span>{{ pct(poll, option) }}%</span>
            </span>
          </button>
        </div>

        <p v-if="poll.voted" class="voted-note">
          <IconSymbol name="success" :size="16" />
          You voted in this poll.
        </p>
        <p v-else-if="poll.status === 'open'" class="vote-hint">Select an option to cast your vote.</p>
        <button
          v-if="canCreate && poll.status === 'open'"
          class="btn btn-ghost btn-sm close-poll"
          type="button"
          @click="closePoll(poll)"
        >
          Close poll
        </button>
      </article>
    </section>

    <div v-else class="empty-state" data-reveal>
      <IconSymbol name="poll" :size="38" />
      <strong>No polls yet</strong>
      <span>Community decisions will appear here when secretary or committee opens a poll.</span>
    </div>

    <AppModal v-if="showAdd" title="Create a poll" @close="showAdd = false">
      <div v-if="createSuccess" class="success-strip" role="status">
        <IconSymbol name="success" :size="18" />
        {{ createSuccess }}
      </div>

      <label class="field" for="poll-question">
        <span>Question</span>
        <input
          id="poll-question"
          class="input"
          v-model="form.question"
          placeholder="e.g. Should we install EV charging points?"
          :aria-invalid="!!formErrors.question"
          aria-describedby="poll-question-error"
          @blur="touched.question = true"
        />
      </label>
      <p id="poll-question-error" v-if="formErrors.question" class="field-error">{{ formErrors.question }}</p>

      <label class="field" for="poll-closes">
        <span>Closes on</span>
        <input
          id="poll-closes"
          class="input"
          type="date"
          v-model="form.closes"
          :aria-invalid="!!formErrors.closes"
          aria-describedby="poll-closes-error"
          @blur="touched.closes = true"
        />
      </label>
      <p id="poll-closes-error" v-if="formErrors.closes" class="field-error">{{ formErrors.closes }}</p>

      <fieldset class="option-field">
        <legend>Options</legend>
        <div v-for="(option, index) in form.options" :key="index" class="option-input-row">
          <input
            class="input"
            v-model="form.options[index]"
            :placeholder="`Option ${index + 1}`"
            @blur="touched.options = true"
          />
          <button
            class="btn btn-ghost btn-sm"
            type="button"
            :disabled="form.options.length <= 2"
            @click="removeOption(index)"
          >
            Remove
          </button>
        </div>
      </fieldset>
      <p v-if="formErrors.options" class="field-error">{{ formErrors.options }}</p>

      <button class="btn btn-ghost btn-sm mb-16" type="button" @click="addOption">
        <IconSymbol name="plus" :size="15" />
        Add option
      </button>
      <button class="btn btn-primary btn-block" type="button" :disabled="busy" @click="create">
        {{ busy ? 'Launching...' : 'Launch poll' }}
      </button>
    </AppModal>
  </div>
</template>

<style scoped>
.polls-page {
  display: grid;
  gap: 16px;
}

.poll-hero {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.poll-pill,
.poll-meta,
.notice-strip,
.close-poll,
.voted-note,
.success-strip {
  display: flex;
  align-items: center;
  gap: 8px;
}

.notice-strip.error {
  background: var(--c-danger-soft);
  color: var(--c-danger);
}

.close-poll {
  justify-self: flex-start;
}

.poll-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.poll-hero h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.poll-hero p,
.poll-meta,
.vote-hint,
.empty-state span {
  margin: 0;
  color: var(--c-text-soft);
}

.poll-hero p {
  margin-top: 6px;
  max-width: 58ch;
}

.poll-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.poll-stats div {
  min-height: 86px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.poll-stats span,
.poll-meta,
.vote-hint {
  font-size: 0.84rem;
}

.poll-stats strong {
  display: block;
  margin-top: 12px;
  font-size: 1.55rem;
  font-variant-numeric: tabular-nums;
}

.notice-strip,
.success-strip {
  border-radius: 12px;
  padding: 11px 12px;
  background: var(--c-success-soft);
  color: var(--c-success);
  font-size: 0.86rem;
  font-weight: 700;
}

.poll-list {
  display: grid;
  gap: 12px;
}

.poll-card {
  display: grid;
  gap: 12px;
  border: 1px solid var(--c-border);
  border-radius: 16px;
  padding: 16px;
  background: var(--c-surface);
  box-shadow: var(--shadow-sm);
}

.poll-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.poll-top h3 {
  font-size: 1.02rem;
}

.poll-meta {
  flex-wrap: wrap;
}

.poll-options {
  display: grid;
  gap: 8px;
}

.poll-option {
  position: relative;
  min-height: 48px;
  overflow: hidden;
  border: 1px solid var(--c-border);
  border-radius: 12px;
  padding: 0;
  background: var(--c-surface);
  color: var(--c-text);
  text-align: left;
}

.poll-option:not(:disabled):hover {
  border-color: var(--c-primary);
}

.poll-option:disabled {
  cursor: default;
  opacity: 1;
}

.option-fill {
  position: absolute;
  inset: 0 auto 0 0;
  background: var(--c-primary-soft);
  transition: width 0.28s ease;
}

.option-content {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  width: 100%;
  padding: 12px 13px;
  font-weight: 750;
}

.option-content span {
  font-variant-numeric: tabular-nums;
}

.voted-note {
  width: fit-content;
  border-radius: 999px;
  padding: 5px 10px;
  background: var(--c-success-soft);
  color: var(--c-success);
  font-size: 0.84rem;
  font-weight: 750;
}

.field > span,
.option-field legend {
  display: block;
  margin-bottom: 6px;
  color: var(--c-text-soft);
  font-size: 0.82rem;
  font-weight: 700;
}

.field-error {
  margin: -8px 0 12px;
  color: var(--c-danger);
  font-size: 0.82rem;
  font-weight: 700;
}

.option-field {
  display: grid;
  gap: 8px;
  margin: 0 0 10px;
  padding: 0;
  border: 0;
}

.option-input-row {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 8px;
}

.empty-state {
  display: grid;
  place-items: center;
  gap: 8px;
  border: 1px dashed var(--c-border);
  border-radius: 16px;
  padding: 36px 16px;
  color: var(--c-text-soft);
  text-align: center;
}

@media (min-width: 760px) {
  .poll-hero {
    grid-template-columns: 1fr 280px;
    align-items: center;
  }
}

@media (max-width: 520px) {
  .poll-top,
  .option-content,
  .option-input-row {
    grid-template-columns: 1fr;
  }

  .poll-top {
    display: grid;
  }
}
</style>
