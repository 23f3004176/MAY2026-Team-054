<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { inr } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const input = ref('')
const typing = ref(false)
const scroller = ref(null)
const pageRef = ref(null)
const messages = ref([
  {
    from: 'bot',
    text: "Hi, I'm Habi. I can answer society questions about dues, complaints, visitors, documents, polls, and announcements using this V1 demo data.",
  },
])
const suggestions = [
  'What are my pending dues?',
  'How do I pre-approve a visitor?',
  'What complaints are open?',
  'When is the AGM?',
  'Clubhouse timings?',
]

function answer(question) {
  const text = question.toLowerCase()
  if (text.includes('due') || text.includes('maintenance') || text.includes('pay')) {
    return `Your pending maintenance is ${inr(data.pendingDuesTotal)} for ${data.pendingDues.map((due) => due.month).join(', ') || 'nothing pending'}. Open Pay Bills to complete the payment flow.`
  }
  if (text.includes('visitor') || text.includes('guest') || text.includes('approve')) {
    return 'Open My Visitors, choose Pre-approve, enter guest details, and share the generated pass code. Security verifies the code at the gate.'
  }
  if (text.includes('complaint') || text.includes('open')) {
    return `There are ${data.openComplaints.length} active complaints. Raise a new complaint from Complaints; AI routing suggests the first owner, and secretary can update status and remarks.`
  }
  if (text.includes('agm') || text.includes('meeting')) {
    return 'The next AGM is on 14 July 2026 at 6 PM in the clubhouse. The agenda is available in Documents.'
  }
  if (text.includes('clubhouse') || text.includes('gym') || text.includes('timing')) {
    return 'The clubhouse gym is open 5 AM-10 PM. New equipment was announced recently, so residents can check Announcements for the latest notice.'
  }
  if (text.includes('water')) {
    return 'Water supply maintenance is scheduled on 2 July from 10 AM to 1 PM for tank cleaning.'
  }
  return 'I can help with dues, complaints, visitors, announcements, polls, and documents in this simulated V1 assistant. Try one of the suggestions below.'
}

async function send(text) {
  const question = (text ?? input.value).trim()
  if (!question || typing.value) return

  messages.value.push({ from: 'user', text: question })
  input.value = ''
  await scroll()
  typing.value = true
  await new Promise((resolve) => window.setTimeout(resolve, 520))
  typing.value = false
  messages.value.push({ from: 'bot', text: answer(question) })
  await scroll()
}

async function scroll() {
  await nextTick()
  if (scroller.value) scroller.value.scrollTop = scroller.value.scrollHeight
}

onMounted(() => {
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
  <div class="assistant-page" ref="pageRef">
    <PageHeader title="AI Assistant" sub="Ask practical society questions and get contextual demo answers." />

    <section class="assistant-head card" data-reveal>
      <span class="bot-avatar">
        <IconSymbol name="assistant" :size="24" />
      </span>
      <div>
        <h2>Habi answers from society context</h2>
        <p>Simulated assistant responses use maintenance, visitor, complaint, announcement, and document data already in this frontend.</p>
      </div>
    </section>

    <section class="chat-panel" data-reveal>
      <div ref="scroller" class="chat-body" aria-live="polite" aria-label="Conversation">
        <div v-for="(message, index) in messages" :key="index" class="msg" :class="message.from">
          <span v-if="message.from === 'bot'" class="msg-avatar">
            <IconSymbol name="assistant" :size="15" />
          </span>
          <div class="bubble">{{ message.text }}</div>
        </div>
        <div v-if="typing" class="msg bot" role="status">
          <span class="msg-avatar"><IconSymbol name="assistant" :size="15" /></span>
          <div class="bubble typing" aria-label="Habi is typing">
            <span></span><span></span><span></span>
          </div>
        </div>
      </div>

      <div class="suggestions" aria-label="Suggested questions">
        <button v-for="suggestion in suggestions" :key="suggestion" class="chip" type="button" @click="send(suggestion)">
          {{ suggestion }}
        </button>
      </div>

      <form class="chat-input" @submit.prevent="send()">
        <label class="sr-label" for="assistant-input">Ask Habi</label>
        <input
          id="assistant-input"
          class="input"
          v-model="input"
          placeholder="Ask about dues, visitors, complaints..."
          autocomplete="off"
        />
        <button class="btn btn-primary" type="submit" :disabled="typing || !input.trim()" aria-label="Send message">
          <IconSymbol name="send" :size="18" />
        </button>
      </form>
    </section>
  </div>
</template>

<style scoped>
.assistant-page {
  display: grid;
  gap: 16px;
}

.assistant-head {
  display: flex;
  align-items: center;
  gap: 12px;
}

.assistant-head h2 {
  font-size: 1.05rem;
}

.assistant-head p {
  max-width: 72ch;
  margin: 4px 0 0;
  color: var(--c-text-soft);
  font-size: 0.9rem;
}

.bot-avatar,
.msg-avatar {
  display: grid;
  place-items: center;
  flex: none;
  background: var(--c-primary-soft);
  color: var(--c-primary);
}

.bot-avatar {
  width: 46px;
  height: 46px;
  border-radius: 14px;
}

.msg-avatar {
  width: 28px;
  height: 28px;
  border-radius: 10px;
  margin-top: 3px;
}

.chat-panel {
  display: grid;
  min-height: min(620px, calc(100vh - var(--header-h) - var(--nav-h) - 180px));
  border: 1px solid var(--c-border);
  border-radius: 16px;
  background: var(--c-surface);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.chat-body {
  min-height: 360px;
  max-height: 55vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 16px;
  background: linear-gradient(180deg, var(--c-surface-muted), #fff 36%);
}

.msg {
  display: flex;
  align-items: flex-start;
  gap: 8px;
}

.msg.user {
  justify-content: flex-end;
}

.bubble {
  max-width: min(78%, 680px);
  border-radius: 16px;
  padding: 11px 14px;
  font-size: 0.92rem;
  line-height: 1.46;
}

.msg.bot .bubble {
  border: 1px solid var(--c-border);
  border-bottom-left-radius: 5px;
  background: #fff;
}

.msg.user .bubble {
  border-bottom-right-radius: 5px;
  background: var(--c-primary);
  color: #fff;
}

.typing {
  display: flex;
  gap: 5px;
  align-items: center;
  min-width: 58px;
}

.typing span {
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: var(--c-text-faint);
  animation: blink 1s infinite;
}

.typing span:nth-child(2) { animation-delay: 0.16s; }
.typing span:nth-child(3) { animation-delay: 0.32s; }

.suggestions {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  padding: 12px 14px 4px;
}

.chip {
  flex: none;
  min-height: 44px;
  border: 1px solid var(--c-border);
  border-radius: 999px;
  padding: 7px 12px;
  background: #fff;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 700;
}

.chip:hover {
  border-color: var(--c-primary);
  background: var(--c-primary-soft);
}

.chat-input {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 8px;
  padding: 12px 14px 14px;
}

.sr-label {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
}

@keyframes blink {
  0%, 60%, 100% { opacity: 0.35; }
  30% { opacity: 1; }
}

@media (prefers-reduced-motion: reduce) {
  .typing span {
    animation: none;
  }
}

@media (max-width: 640px) {
  .assistant-head {
    align-items: flex-start;
  }

  .bubble {
    max-width: 88%;
  }
}
</style>
