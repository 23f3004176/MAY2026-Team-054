<script setup>
import { ref } from 'vue'
import { useDataStore } from '@/stores/data'
import { inr } from '@/utils/format'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const tab = ref('report')

// Financial report
const reportState = ref('idle')
function genReport() {
  reportState.value = 'generating'
  setTimeout(() => { reportState.value = 'ready' }, 1400)
}

// MoM generator
const momState = ref('idle')
const transcript = ref('')
const mom = ref(null)
function genMom() {
  momState.value = 'processing'
  setTimeout(() => {
    mom.value = {
      title: 'Committee Meeting — Minutes',
      date: '2026-06-30',
      summary: 'The committee reviewed June finances, approved the EV-charging proposal pending a poll, and prioritised the basement water-leakage complaint.',
      decisions: [
        'Approve repainting of Block C (vendor: ColorPro).',
        'Initiate resident poll on EV charging funding model.',
        'Escalate basement parking water leakage as high priority.',
      ],
      actions: [
        { task: 'Follow up with 18 maintenance defaulters', owner: 'Treasurer', due: '2026-07-08' },
        { task: 'Publish AGM agenda to Documents', owner: 'Secretary', due: '2026-07-05' },
        { task: 'Schedule plumber for basement leak', owner: 'Secretary', due: '2026-07-01' },
      ],
    }
    momState.value = 'ready'
  }, 1600)
}
</script>

<template>
  <div>
    <PageHeader title="Reports & Meeting Minutes" sub="AI-generated financial reports and MoM summaries" />

    <div class="tabs mb-16">
      <button class="tab" :class="{ active: tab === 'report' }" @click="tab = 'report'"><IconSymbol name="report" :size="15" /> Financial Report</button>
      <button class="tab" :class="{ active: tab === 'mom' }" @click="tab = 'mom'"><IconSymbol name="tasks" :size="15" /> Meeting Minutes</button>
    </div>

    <!-- Financial report -->
    <div v-if="tab === 'report'">
      <div v-if="reportState === 'idle'" class="card center" style="padding:32px">
        <div class="report-icon"><IconSymbol name="report" :size="38" /></div>
        <p style="font-weight:600" class="mt-8">Generate monthly financial report</p>
        <p class="muted" style="font-size:0.86rem">AI compiles collections, expenses and category breakdown into a shareable report.</p>
        <button class="btn btn-primary mt-16" @click="genReport">Generate June 2026 report</button>
      </div>

      <div v-else-if="reportState === 'generating'" class="card center" style="padding:40px">
        <div class="scanner"><IconSymbol name="chart" :size="46" /></div><p class="mt-16" style="font-weight:600">Compiling report…</p>
      </div>

      <div v-else class="card">
        <div class="row-between mb-16">
          <div><strong>Financial Report — June 2026</strong><div class="faint ai-meta"><IconSymbol name="assistant" :size="13" /> {{ data.society.name }} · AI-generated</div></div>
          <button class="btn btn-sm"><IconSymbol name="download" :size="15" /> Export PDF</button>
        </div>
        <div class="rep-row"><span>Maintenance collected</span><strong class="ok">{{ inr(data.collectionStats.collected) }}</strong></div>
        <div class="rep-row"><span>Total expenses</span><strong class="warn">{{ inr(data.totalExpenses) }}</strong></div>
        <div class="rep-row"><span>Net balance</span><strong>{{ inr(data.collectionStats.collected - data.totalExpenses) }}</strong></div>
        <div class="rep-row"><span>Defaulters</span><strong>{{ data.collectionStats.defaulters }}</strong></div>
        <div class="divider"></div>
        <div class="card-title mb-8" style="font-size:0.9rem">Expense breakdown</div>
        <div v-for="c in data.expenseByCategory" :key="c.category" class="rep-row sm"><span>{{ c.category }}</span><span>{{ inr(c.amount) }}</span></div>
        <p class="muted mt-16 summary-note"><IconSymbol name="pin" :size="15" /> Summary: Collections covered all operating expenses with a healthy surplus. One transaction was flagged for review.</p>
      </div>
    </div>

    <!-- MoM -->
    <div v-else>
      <div v-if="momState !== 'ready'" class="card">
        <p class="muted mb-16" style="font-size:0.88rem">Paste a meeting transcript or recording notes — AI converts it into structured minutes with decisions and action items.</p>
        <textarea class="textarea" v-model="transcript" placeholder="Paste meeting notes or transcript here… (demo will generate a sample MoM)" style="min-height:130px"></textarea>
        <button class="btn btn-primary btn-block mt-16" :disabled="momState === 'processing'" @click="genMom">
          <template v-if="momState === 'processing'">Summarising…</template>
          <template v-else><IconSymbol name="assistant" :size="17" /> Generate Minutes</template>
        </button>
      </div>

      <div v-else class="card">
        <div class="row-between mb-16">
          <div><strong>{{ mom.title }}</strong><div class="faint ai-meta"><IconSymbol name="assistant" :size="13" /> {{ mom.date }} · AI summary</div></div>
          <button class="btn btn-sm" @click="momState = 'idle'">New</button>
        </div>
        <p class="mb-16">{{ mom.summary }}</p>
        <div class="card-title mb-8 icon-title"><IconSymbol name="decisions" :size="16" /> Decisions</div>
        <ul class="bullets mb-16"><li v-for="(d, i) in mom.decisions" :key="i">{{ d }}</li></ul>
        <div class="card-title mb-8 icon-title"><IconSymbol name="tasks" :size="16" /> Action items</div>
        <div v-for="(a, i) in mom.actions" :key="i" class="action">
          <div class="grow"><strong>{{ a.task }}</strong><div class="faint" style="font-size:0.76rem">{{ a.owner }} · due {{ a.due }}</div></div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.rep-row { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid var(--c-border); font-size: 0.92rem; }
.rep-row.sm { padding: 7px 0; font-size: 0.86rem; color: var(--c-text-soft); }
.ok { color: var(--c-success); } .warn { color: var(--c-warn); }
.report-icon { width: 62px; height: 62px; display: grid; place-items: center; margin: 0 auto; border-radius: 18px; color: var(--c-primary); background: var(--c-primary-soft); }
.scanner { color: var(--c-primary); display: inline-block; animation: pulse 1.2s infinite; }
@keyframes pulse { 0%,100% { opacity: .4; } 50% { opacity: 1; } }
.bullets li { padding: 6px 0 6px 4px; font-size: 0.9rem; }
.action { display: flex; align-items: center; gap: 10px; padding: 10px 12px; background: var(--c-bg); border-radius: 10px; margin-bottom: 8px; }
.ai-meta, .summary-note, .icon-title { display: flex; align-items: center; gap: 7px; font-size: 0.84rem; }
.ai-meta { font-size: 0.76rem; margin-top: 2px; }
</style>
