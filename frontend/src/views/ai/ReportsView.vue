<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { apiRequest } from '@/services/api'
import { inr } from '@/utils/format'
import { renderMarkdown } from '@/utils/markdown'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const pageRef = ref(null)
const tab = ref('report')
const reportState = ref('idle')
const momState = ref('idle')
const transcript = ref('')
const exportNotice = ref('')
const mom = ref(null)
const generatedSummary = ref('')
const aiError = ref('')

const netBalance = computed(() => data.collectionStats.collected - data.totalExpenses)
const reportRows = computed(() => [
  { label: 'Maintenance collected', value: inr(data.collectionStats.collected), tone: 'success' },
  { label: 'Total expenses', value: inr(data.totalExpenses), tone: 'warn' },
  { label: 'Net operating balance', value: inr(netBalance.value), tone: 'primary' },
  { label: 'Defaulters', value: data.collectionStats.defaulters, tone: 'info' },
])

async function genReport() {
  reportState.value = 'generating'
  exportNotice.value = ''
  aiError.value = ''
  try {
    const result = await apiRequest('/ai/reports/financial-summary', { method: 'POST', body: {} })
    generatedSummary.value = result.data.summary
    reportState.value = 'ready'
  } catch (error) {
    aiError.value = (error.status === 503 && error.code === 'NETWORK_ERROR')
      ? 'AI unavailable. Configure GEMINI_API_KEY on the backend to generate report summaries.'
      : (error.message || 'AI unavailable. Configure GEMINI_API_KEY on the backend to generate report summaries.')
    reportState.value = 'idle'
  }
}

async function genMom() {
  momState.value = 'processing'
  exportNotice.value = ''
  aiError.value = ''
  const notes = transcript.value.trim() || 'Committee reviewed June finances, pending dues, open complaints, vendor work progress, and upcoming resident poll communication.'
  try {
    const result = await apiRequest('/ai/reports/mom', {
      method: 'POST',
      body: { notes },
    })
    mom.value = {
      title: 'Committee Meeting Minutes',
      date: new Date().toISOString().slice(0, 10),
      summary: result.data.summary,
      decisions: result.data.decisions || [],
      actions: (result.data.action_items || []).map((item) => ({
        task: item.item,
        owner: item.owner || 'Unassigned',
        due: item.due || 'No date',
      })),
    }
    momState.value = 'ready'
  } catch (error) {
    aiError.value = (error.status === 503 && error.code === 'NETWORK_ERROR')
      ? 'AI unavailable. Configure GEMINI_API_KEY on the backend to generate meeting minutes.'
      : (error.message || 'AI unavailable. Configure GEMINI_API_KEY on the backend to generate meeting minutes.')
    momState.value = 'idle'
  }
}

function exportFile(kind) {
  exportNotice.value = `${kind} export is ready for browser print/download workflow.`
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
  <div class="reports-page" ref="pageRef">
    <PageHeader title="Reports & Meeting Minutes" sub="Generate structured finance reports and committee summaries." />

    <section class="reports-hero" data-reveal>
      <div>
        <span class="reports-pill">
          <IconSymbol name="report" :size="16" />
          AI document desk
        </span>
        <h2>Financial reports and MoM in reviewable format</h2>
        <p>Every generated output stays structured, inspectable, and export-ready for committee or society records.</p>
      </div>
      <div class="reports-stat">
        <span>Net balance</span>
        <strong>{{ inr(netBalance) }}</strong>
        <small>June 2026 draft report</small>
      </div>
    </section>

    <div v-if="exportNotice" class="notice-strip" role="status" data-reveal>
      <IconSymbol name="download" :size="18" />
      {{ exportNotice }}
    </div>
    <div v-if="aiError" class="notice-strip error" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ aiError }}
    </div>

    <section class="tabs report-tabs" data-reveal aria-label="Report tool">
      <button class="tab" :class="{ active: tab === 'report' }" type="button" @click="tab = 'report'">
        <IconSymbol name="report" :size="15" />
        Financial Report
      </button>
      <button class="tab" :class="{ active: tab === 'mom' }" type="button" @click="tab = 'mom'">
        <IconSymbol name="tasks" :size="15" />
        Meeting Minutes
      </button>
    </section>

    <section v-if="tab === 'report'" data-reveal>
      <div v-if="reportState === 'idle'" class="generator-card card">
        <span class="generator-icon">
          <IconSymbol name="report" :size="38" />
        </span>
        <h3>Generate June 2026 financial report</h3>
        <p>AI compiles collection, expenses, category breakdown, defaulters, and a treasurer-ready summary.</p>
        <button class="btn btn-primary" type="button" @click="genReport">
          <IconSymbol name="assistant" :size="17" />
          Generate report
        </button>
      </div>

      <div v-else-if="reportState === 'generating'" class="generator-card card" role="status">
        <span class="generator-icon pulsing">
          <IconSymbol name="chart" :size="42" />
        </span>
        <h3>Compiling report</h3>
        <p>Summarising collections, expense categories, and flagged treasury items.</p>
      </div>

      <div v-else class="report-card card">
        <div class="report-head">
          <div>
            <h3>Financial Report — June 2026</h3>
            <p><IconSymbol name="assistant" :size="14" /> {{ data.society.name }} · AI-generated draft</p>
          </div>
          <button class="btn btn-sm" type="button" @click="exportFile('Financial report PDF')">
            <IconSymbol name="download" :size="15" />
            Export PDF
          </button>
        </div>

        <div class="report-grid">
          <div v-for="row in reportRows" :key="row.label" class="report-metric" :class="row.tone">
            <span>{{ row.label }}</span>
            <strong>{{ row.value }}</strong>
          </div>
        </div>

        <div class="breakdown">
          <h4>Expense breakdown</h4>
          <div v-for="category in data.expenseByCategory" :key="category.category" class="breakdown-row">
            <span>{{ category.category }}</span>
            <strong>{{ inr(category.amount) }}</strong>
          </div>
        </div>

        <div class="summary-note">
          <IconSymbol name="pin" :size="16" />
          <!-- Model prose: renderMarkdown escapes before formatting. -->
          <div class="ai-prose" v-html="renderMarkdown(generatedSummary)"></div>
        </div>
      </div>
    </section>

    <section v-else data-reveal>
      <div v-if="momState !== 'ready'" class="mom-card card">
        <h3>Generate meeting minutes</h3>
        <p>Paste notes or transcript text. The simulated AI produces summary, decisions, and action items.</p>
        <label class="field" for="mom-transcript">
          <span>Meeting notes or transcript</span>
          <textarea
            id="mom-transcript"
            class="textarea"
            v-model="transcript"
            placeholder="Paste meeting notes here. A sample MoM will be generated for this V1 demo."
          ></textarea>
        </label>
        <button class="btn btn-primary btn-block" type="button" :disabled="momState === 'processing'" @click="genMom">
          <IconSymbol :name="momState === 'processing' ? 'ellipsis' : 'assistant'" :size="17" />
          {{ momState === 'processing' ? 'Summarising...' : 'Generate minutes' }}
        </button>
      </div>

      <div v-else class="mom-output card">
        <div class="report-head">
          <div>
            <h3>{{ mom.title }}</h3>
            <p><IconSymbol name="assistant" :size="14" /> {{ mom.date }} · AI summary</p>
          </div>
          <div class="output-actions">
            <button class="btn btn-sm" type="button" @click="momState = 'idle'">New</button>
            <button class="btn btn-primary btn-sm" type="button" @click="exportFile('Meeting minutes PDF')">
              <IconSymbol name="download" :size="15" />
              Export
            </button>
          </div>
        </div>
        <div class="mom-summary ai-prose" v-html="renderMarkdown(mom.summary)"></div>

        <div class="mom-section">
          <h4><IconSymbol name="decisions" :size="16" /> Decisions</h4>
          <ul>
            <li v-for="decision in mom.decisions" :key="decision">{{ decision }}</li>
          </ul>
        </div>

        <div class="mom-section">
          <h4><IconSymbol name="tasks" :size="16" /> Action items</h4>
          <article v-for="action in mom.actions" :key="action.task" class="action-row">
            <strong>{{ action.task }}</strong>
            <span>{{ action.owner }} · due {{ action.due }}</span>
          </article>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.reports-page {
  display: grid;
  gap: 16px;
}

.reports-hero {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.reports-pill,
.notice-strip,
.report-head,
.report-head p,
.mom-section h4,
.output-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.summary-note {
  display: flex;
  align-items: flex-start;
  gap: 8px;
}

.summary-note svg {
  flex: none;
  margin-top: 2px;
}

.reports-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.reports-hero h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.reports-hero p,
.reports-stat span,
.reports-stat small,
.generator-card p,
.report-head p,
.report-metric span,
.summary-note,
.mom-card p,
.mom-summary,
.action-row span {
  margin: 0;
  color: var(--c-text-soft);
}

.reports-hero p {
  margin-top: 6px;
  max-width: 62ch;
}

.reports-stat {
  min-height: 92px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.reports-stat span,
.reports-stat small,
.report-head p,
.summary-note,
.action-row span {
  font-size: 0.84rem;
}

.reports-stat strong {
  display: block;
  margin-top: 12px;
  font-size: 1.2rem;
}

.notice-strip {
  border-radius: 12px;
  padding: 11px 12px;
  background: var(--c-info-soft);
  color: var(--c-info);
  font-size: 0.86rem;
  font-weight: 700;
}

.notice-strip.error {
  background: var(--c-danger-soft);
  color: var(--c-danger);
}

.report-tabs .tab {
  display: inline-flex;
  align-items: center;
  gap: 7px;
}

.generator-card {
  display: grid;
  place-items: center;
  gap: 12px;
  text-align: center;
  padding: 34px 20px;
}

.generator-icon {
  width: 68px;
  height: 68px;
  display: grid;
  place-items: center;
  border-radius: 18px;
  background: var(--c-primary-soft);
  color: var(--c-primary);
}

.pulsing {
  animation: pulse 1.1s infinite;
}

.report-card,
.mom-output,
.mom-card {
  display: grid;
  gap: 16px;
}

.report-head {
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
}

.report-head h3,
.generator-card h3,
.mom-card h3 {
  font-size: 1.04rem;
}

.report-grid {
  display: grid;
  gap: 10px;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
}

.report-metric {
  border-radius: 12px;
  padding: 12px;
  background: var(--c-surface-muted);
}

.report-metric strong {
  display: block;
  margin-top: 8px;
  font-size: 1.05rem;
  font-variant-numeric: tabular-nums;
}

.report-metric.success strong { color: var(--c-success); }
.report-metric.warn strong { color: var(--c-warn); }
.report-metric.primary strong { color: var(--c-primary); }
.report-metric.info strong { color: var(--c-info); }

.breakdown {
  display: grid;
  gap: 7px;
}

.breakdown h4,
.mom-section h4 {
  margin: 0;
  font-size: 0.95rem;
}

.breakdown-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 9px 0;
  border-bottom: 1px solid var(--c-border);
}

.summary-note {
  align-items: flex-start;
  border-radius: 12px;
  padding: 10px 12px;
  background: var(--c-primary-soft);
  color: var(--c-primary);
}

.field > span {
  display: block;
  margin-bottom: 6px;
  color: var(--c-text-soft);
  font-size: 0.82rem;
  font-weight: 700;
}

.mom-card .textarea {
  min-height: 150px;
}

.mom-section {
  display: grid;
  gap: 8px;
}

.mom-section ul {
  display: grid;
  gap: 7px;
  padding-left: 18px;
  list-style: disc;
}

.action-row {
  display: grid;
  gap: 3px;
  border-radius: 12px;
  padding: 11px 12px;
  background: var(--c-surface-muted);
}

@keyframes pulse {
  0%, 100% { opacity: 0.55; transform: scale(0.97); }
  50% { opacity: 1; transform: scale(1.03); }
}

@media (min-width: 760px) {
  .reports-hero {
    grid-template-columns: 1fr 280px;
    align-items: center;
  }
}

@media (prefers-reduced-motion: reduce) {
  .pulsing {
    animation: none;
  }
}

@media (max-width: 640px) {
  .report-head {
    flex-wrap: wrap;
  }

  .output-actions {
    width: 100%;
  }
}
</style>
