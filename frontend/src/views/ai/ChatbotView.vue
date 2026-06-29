<script setup>
import { ref, nextTick } from 'vue'
import { useDataStore } from '@/stores/data'
import { inr } from '@/utils/format'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const input = ref('')
const typing = ref(false)
const scroller = ref(null)
const messages = ref([
  { from: 'bot', text: "Hi! I'm Habi, your society AI assistant. Ask me about maintenance dues, complaints, visitors, timings or events." },
])
const suggestions = ['What are my pending dues?', 'How do I pre-approve a visitor?', 'When is the AGM?', 'Clubhouse timings?']

function answer(q) {
  const t = q.toLowerCase()
  if (t.includes('due') || t.includes('maintenance') || t.includes('pay'))
    return `Your pending maintenance is ${inr(data.pendingDuesTotal)} for ${data.pendingDues.map(d => d.month).join(', ') || 'nothing — you are all paid up!'}. You can pay online from the "Pay Bills" section.`
  if (t.includes('visitor') || t.includes('guest') || t.includes('approve'))
    return 'To pre-approve a visitor, open "My Visitors", choose "Pre-approve", enter the guest details, and share the generated entry pass code with security. Recurring help can be approved once.'
  if (t.includes('complaint'))
    return 'Open "Complaints", choose "Raise complaint", pick a category, and our AI will auto-route it to the right vendor. You can track status anytime.'
  if (t.includes('agm') || t.includes('meeting'))
    return 'The next AGM is on 14 July 2026 at 6 PM in the clubhouse. The agenda is available in Documents.'
  if (t.includes('clubhouse') || t.includes('gym') || t.includes('timing'))
    return 'The clubhouse gym is open 5 AM–10 PM. New treadmills and free weights were recently installed.'
  if (t.includes('water'))
    return 'Heads up: water supply will be interrupted on 2 July from 10 AM to 1 PM for tank cleaning.'
  return "I'm a demo assistant, so I can help with dues, complaints, visitors, the AGM, and clubhouse info. Try one of the suggestions below!"
}

async function send(text) {
  const q = (text ?? input.value).trim()
  if (!q) return
  messages.value.push({ from: 'user', text: q })
  input.value = ''
  await scroll()
  typing.value = true
  await new Promise((r) => setTimeout(r, 650))
  typing.value = false
  messages.value.push({ from: 'bot', text: answer(q) })
  await scroll()
}
async function scroll() {
  await nextTick()
  if (scroller.value) scroller.value.scrollTop = scroller.value.scrollHeight
}
</script>

<template>
  <div class="chat-wrap">
    <div class="chat-head card">
      <span class="bot-ava"><IconSymbol name="assistant" :size="22" /></span>
      <div><strong>Habi — AI Assistant</strong><div class="faint" style="font-size:0.76rem">Always available · instant answers</div></div>
    </div>

    <div ref="scroller" class="chat-body">
      <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.from">
        <div class="bubble">{{ m.text }}</div>
      </div>
      <div v-if="typing" class="msg bot"><div class="bubble typing"><span></span><span></span><span></span></div></div>
    </div>

    <div class="sugg">
      <button v-for="s in suggestions" :key="s" class="chip" @click="send(s)">{{ s }}</button>
    </div>

    <form class="chat-input" @submit.prevent="send()">
      <input class="input" v-model="input" placeholder="Ask about your society..." />
      <button class="btn btn-primary" type="submit" aria-label="Send message"><IconSymbol name="send" :size="18" /></button>
    </form>
  </div>
</template>

<style scoped>
.chat-wrap { display: flex; flex-direction: column; height: calc(100vh - var(--header-h) - var(--nav-h) - 40px); }
@media (min-width: 900px) { .chat-wrap { height: calc(100vh - var(--header-h) - 60px); } }
.chat-head { display: flex; align-items: center; gap: 10px; }
.bot-ava { width: 40px; height: 40px; border-radius: 50%; background: var(--c-primary-soft); color: var(--c-primary); display: grid; place-items: center; }
.chat-body { flex: 1; overflow-y: auto; padding: 14px 2px; display: flex; flex-direction: column; gap: 10px; }
.msg { display: flex; }
.msg.user { justify-content: flex-end; }
.bubble { max-width: 80%; padding: 11px 14px; border-radius: 16px; font-size: 0.9rem; line-height: 1.45; }
.msg.bot .bubble { background: #fff; border: 1px solid var(--c-border); border-bottom-left-radius: 4px; }
.msg.user .bubble { background: var(--c-primary); color: #fff; border-bottom-right-radius: 4px; }
.typing { display: flex; gap: 4px; }
.typing span { width: 7px; height: 7px; border-radius: 50%; background: var(--c-text-faint); animation: blink 1s infinite; }
.typing span:nth-child(2) { animation-delay: .2s; } .typing span:nth-child(3) { animation-delay: .4s; }
@keyframes blink { 0%, 60%, 100% { opacity: .3; } 30% { opacity: 1; } }
.sugg { display: flex; gap: 6px; overflow-x: auto; padding: 6px 0; }
.chip { white-space: nowrap; padding: 7px 12px; border-radius: 999px; border: 1px solid var(--c-border); background: #fff; font-size: 0.8rem; font-weight: 600; color: var(--c-primary); }
.chat-input { display: flex; gap: 8px; padding-top: 8px; }
</style>
