<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useDataStore } from '@/stores/data'
import { ROLES } from '@/config/roles'
import { inr, inrShort } from '@/utils/format'
import StatCard from '@/components/StatCard.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const router = useRouter()
const auth = useAuthStore()
const data = useDataStore()
const role = computed(() => auth.role)

const collectionPct = computed(() =>
  Math.round((data.collectionStats.collected / data.collectionStats.expected) * 100))

const roleContext = computed(() => {
  const map = {
    [ROLES.SECRETARY]: {
      headline: 'Keep the society moving with fewer follow-ups.',
      copy: 'Review escalations, publish updates, and keep finance and operations in one calm console.',
      action: 'Review complaints',
      to: '/complaints',
    },
    [ROLES.TREASURER]: {
      headline: 'Track cash flow before it becomes a meeting issue.',
      copy: 'Collections, expense approvals, receipt scanning, and forecasts are grouped for quick review.',
      action: 'Add expense',
      to: '/expenses',
    },
    [ROLES.SECURITY]: {
      headline: 'Verify every entry without slowing the gate.',
      copy: 'Pending visitors, couriers, and staff presence stay visible for the current shift.',
      action: 'Verify visitor',
      to: '/visitors',
    },
    [ROLES.RESIDENT]: {
      headline: 'Handle home tasks without chasing WhatsApp threads.',
      copy: 'Pay dues, raise complaints, pre-approve visitors, and follow community updates from one place.',
      action: 'Pay maintenance',
      to: '/pay',
    },
    [ROLES.COMMITTEE]: {
      headline: 'See governance signals before the next decision.',
      copy: 'Finance, polls, work progress, forecasts, and reports stay ready for committee review.',
      action: 'Open reports',
      to: '/ai/reports',
    },
  }
  return map[role.value] || map[ROLES.RESIDENT]
})

const quickActions = computed(() => {
  const a = {
    [ROLES.SECRETARY]: [
      { icon: 'announcement', label: 'Post announcement', to: '/announcements' },
      { icon: 'complaint', label: 'Review complaints', to: '/complaints' },
      { icon: 'finance', label: 'Finances', to: '/finance' },
      { icon: 'document', label: 'Reports & MoM', to: '/ai/reports' },
    ],
    [ROLES.TREASURER]: [
      { icon: 'expense', label: 'Add expense', to: '/expenses' },
      { icon: 'receipt', label: 'Scan receipt', to: '/ai/receipt' },
      { icon: 'forecast', label: 'Cash forecast', to: '/ai/forecast' },
      { icon: 'finance', label: 'Finances', to: '/finance' },
    ],
    [ROLES.SECURITY]: [
      { icon: 'security', label: 'Verify visitor', to: '/visitors' },
      { icon: 'courier', label: 'Log courier', to: '/courier' },
      { icon: 'assistant', label: 'AI assistant', to: '/ai/chatbot' },
    ],
    [ROLES.RESIDENT]: [
      { icon: 'payment', label: 'Pay maintenance', to: '/pay' },
      { icon: 'complaint', label: 'Raise complaint', to: '/complaints' },
      { icon: 'visitor', label: 'Pre-approve visitor', to: '/preapprove' },
      { icon: 'poll', label: 'Vote in polls', to: '/polls' },
    ],
    [ROLES.COMMITTEE]: [
      { icon: 'finance', label: 'Finances', to: '/finance' },
      { icon: 'poll', label: 'Polls', to: '/polls' },
      { icon: 'forecast', label: 'Forecast', to: '/ai/forecast' },
      { icon: 'document', label: 'Reports', to: '/ai/reports' },
    ],
  }
  return a[role.value] || []
})
</script>

<template>
  <div class="dashboard-page">
    <section class="welcome card mb-16">
      <div>
        <span class="role-pill">
          <IconSymbol :name="auth.profile.icon" :size="16" />
          {{ auth.profile.label }}
        </span>
        <h2>{{ roleContext.headline }}</h2>
        <p>{{ roleContext.copy }}</p>
        <button class="btn btn-primary mt-16" @click="router.push(roleContext.to)">
          {{ roleContext.action }}
          <IconSymbol name="chevron" :size="17" />
        </button>
      </div>
      <div class="society-card">
        <span>{{ data.society.name }}</span>
        <strong>{{ auth.profile.name }}</strong>
        <small>{{ auth.profile.flat }}</small>
      </div>
    </section>

    <!-- Role-specific stat cards -->
    <div class="grid grid-2 grid-3-md stat-grid mb-16">
      <template v-if="role === ROLES.SECRETARY || role === ROLES.COMMITTEE">
        <StatCard icon="cash" :value="inrShort(data.collectionStats.collected)" label="Maintenance collected" :sub="`${collectionPct}% of expected`" tone="success" />
        <StatCard icon="expense" :value="inrShort(data.totalExpenses)" label="Expenses this period" tone="warn" />
        <StatCard icon="complaint" :value="data.openComplaints.length" label="Open complaints" tone="danger" />
        <StatCard icon="visitors" :value="data.collectionStats.defaulters" label="Defaulters" tone="info" />
      </template>

      <template v-else-if="role === ROLES.TREASURER">
        <StatCard icon="cash" :value="inrShort(data.collectionStats.collected)" label="Collected" tone="success" />
        <StatCard icon="expense" :value="inrShort(data.totalExpenses)" label="Total expenses" tone="warn" />
        <StatCard icon="visitors" :value="data.collectionStats.defaulters" label="Pending defaulters" tone="danger" />
        <StatCard icon="forecast" :value="`${collectionPct}%`" label="Collection rate" tone="info" />
      </template>

      <template v-else-if="role === ROLES.SECURITY">
        <StatCard icon="security" :value="data.visitorsAwaiting.length" label="Visitors awaiting" tone="warn" />
        <StatCard icon="visitor" :value="data.visitors.length" label="Visitors today" tone="primary" />
        <StatCard icon="courier" :value="data.couriers.filter(c => c.status === 'at-gate').length" label="Couriers at gate" tone="info" />
        <StatCard icon="guard" :value="data.staff.filter(s => s.role === 'Security' && s.present).length" label="Guards on duty" tone="success" />
      </template>

      <template v-else>
        <StatCard icon="payment" :value="inr(data.pendingDuesTotal)" label="Maintenance due" :sub="data.pendingDues.length ? `Due ${data.pendingDues[0].dueDate}` : 'All clear'" :tone="data.pendingDues.length ? 'danger' : 'success'" />
        <StatCard icon="complaint" :value="data.complaints.filter(c => c.flat === auth.profile.flat).length" label="My complaints" tone="warn" />
        <StatCard icon="visitor" :value="data.preApprovals.length" label="Pre-approved visitors" tone="info" />
        <StatCard icon="poll" :value="data.polls.filter(p => p.status === 'open').length" label="Open polls" tone="primary" />
      </template>
    </div>

    <!-- Quick actions -->
    <div class="section-head">
      <h3>Quick actions</h3>
      <span>{{ quickActions.length }} shortcuts</span>
    </div>
    <div class="grid grid-2 grid-3-md action-grid mb-16">
      <button v-for="qa in quickActions" :key="qa.label" class="card qa" @click="router.push(qa.to)">
        <span class="qa-ico"><IconSymbol :name="qa.icon" :size="22" /></span>
        <span class="qa-label">{{ qa.label }}</span>
        <IconSymbol name="chevron" :size="16" class="qa-arrow" />
      </button>
    </div>

    <!-- Latest announcement -->
    <div class="dashboard-bento">
      <button v-if="data.announcements[0]" class="card announcement-card" @click="router.push('/announcements')">
        <div class="row-between">
          <strong>{{ data.announcements[0].title }}</strong>
          <span v-if="data.announcements[0].pinned" class="badge badge-warn">
            <IconSymbol name="pin" :size="13" />
            Pinned
          </span>
        </div>
        <p class="muted mt-8">{{ data.announcements[0].body }}</p>
        <div class="faint mt-8">{{ data.announcements[0].date }} · {{ data.announcements[0].author }}</div>
      </button>

      <div class="card progress-card">
        <div class="row-between">
          <strong>Collection health</strong>
          <span>{{ collectionPct }}%</span>
        </div>
        <div class="progress mt-16"><span :style="{ width: `${collectionPct}%` }"></span></div>
        <p class="muted mt-8">
          {{ inrShort(data.collectionStats.collected) }} collected from {{ inrShort(data.collectionStats.expected) }} expected.
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard-page { display: flex; flex-direction: column; gap: 4px; }
.welcome {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
  background:
    radial-gradient(circle at 92% 12%, var(--c-accent-soft), transparent 28%),
    linear-gradient(135deg, var(--c-primary-soft), #fff 62%);
}
.welcome h2 { max-width: 720px; margin-top: 12px; font-size: clamp(1.35rem, 3vw, 2rem); letter-spacing: -0.02em; }
.welcome p { max-width: 680px; margin: 8px 0 0; color: var(--c-text-soft); }
.role-pill { display: inline-flex; align-items: center; gap: 7px; color: var(--c-primary); font-size: 0.82rem; font-weight: 800; }
.society-card {
  display: flex;
  flex-direction: column;
  gap: 3px;
  align-self: stretch;
  justify-content: center;
  min-width: 190px;
  padding: 14px;
  border-radius: 14px;
  background: rgba(255,255,255,0.72);
}
.society-card span { color: var(--c-text-soft); font-size: 0.78rem; font-weight: 700; }
.society-card strong { font-size: 1rem; }
.society-card small { color: var(--c-text-faint); font-weight: 700; }
.stat-grid { grid-auto-flow: dense; }
.section-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 8px; }
.section-head h3 { font-size: 1rem; }
.section-head span { color: var(--c-text-faint); font-size: 0.78rem; font-weight: 700; }
.action-grid { grid-auto-flow: dense; }
.qa { position: relative; min-height: 104px; display: flex; flex-direction: column; gap: 10px; align-items: flex-start; border: 1px solid var(--c-border); text-align: left; cursor: pointer; transition: transform .12s ease, border-color .18s ease, background .18s ease; }
.qa:hover { transform: translateY(-2px); border-color: color-mix(in oklch, var(--c-primary), white 32%); background: var(--c-primary-soft); }
.qa:active { transform: scale(0.98); }
.qa-ico { width: 42px; height: 42px; display: grid; place-items: center; border-radius: 12px; color: var(--c-primary); background: color-mix(in oklch, var(--c-primary-soft), white 30%); }
.qa-label { font-weight: 800; font-size: 0.92rem; padding-right: 22px; }
.qa-arrow { position: absolute; right: 14px; bottom: 14px; color: var(--c-text-faint); }
.dashboard-bento { display: grid; grid-template-columns: minmax(0, 1fr); gap: 14px; grid-auto-flow: dense; }
.announcement-card { text-align: left; cursor: pointer; transition: transform .12s ease, border-color .18s ease; }
.announcement-card:hover { transform: translateY(-2px); border-color: color-mix(in oklch, var(--c-primary), white 32%); }
.announcement-card p { font-size: 0.9rem; }
.announcement-card .faint { font-size: 0.76rem; }
.progress-card span { color: var(--c-primary); font-weight: 800; }

@media (min-width: 760px) {
  .welcome { grid-template-columns: minmax(0, 1fr) auto; align-items: stretch; }
  .dashboard-bento { grid-template-columns: minmax(0, 1fr) minmax(260px, 0.42fr); }
}
</style>
