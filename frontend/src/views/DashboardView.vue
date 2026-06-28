<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useDataStore } from '@/stores/data'
import { ROLES } from '@/config/roles'
import { inr, inrShort } from '@/utils/format'
import StatCard from '@/components/StatCard.vue'

const router = useRouter()
const auth = useAuthStore()
const data = useDataStore()
const role = computed(() => auth.role)

const collectionPct = computed(() =>
  Math.round((data.collectionStats.collected / data.collectionStats.expected) * 100))

const quickActions = computed(() => {
  const a = {
    [ROLES.SECRETARY]: [
      { icon: '📢', label: 'Post announcement', to: '/announcements' },
      { icon: '🛠️', label: 'Review complaints', to: '/complaints' },
      { icon: '📊', label: 'Finances', to: '/finance' },
      { icon: '📄', label: 'Reports & MoM', to: '/ai/reports' },
    ],
    [ROLES.TREASURER]: [
      { icon: '🧾', label: 'Add expense', to: '/expenses' },
      { icon: '📸', label: 'Scan receipt', to: '/ai/receipt' },
      { icon: '📈', label: 'Cash forecast', to: '/ai/forecast' },
      { icon: '📊', label: 'Finances', to: '/finance' },
    ],
    [ROLES.SECURITY]: [
      { icon: '🚪', label: 'Verify visitor', to: '/visitors' },
      { icon: '📦', label: 'Log courier', to: '/courier' },
      { icon: '🤖', label: 'AI assistant', to: '/ai/chatbot' },
    ],
    [ROLES.RESIDENT]: [
      { icon: '💳', label: 'Pay maintenance', to: '/pay' },
      { icon: '🛠️', label: 'Raise complaint', to: '/complaints' },
      { icon: '✅', label: 'Pre-approve visitor', to: '/preapprove' },
      { icon: '🗳️', label: 'Vote in polls', to: '/polls' },
    ],
    [ROLES.COMMITTEE]: [
      { icon: '📊', label: 'Finances', to: '/finance' },
      { icon: '🗳️', label: 'Polls', to: '/polls' },
      { icon: '📈', label: 'Forecast', to: '/ai/forecast' },
      { icon: '📄', label: 'Reports', to: '/ai/reports' },
    ],
  }
  return a[role.value] || []
})
</script>

<template>
  <div>
    <div class="welcome card mb-16">
      <div>
        <div class="muted" style="font-size:0.82rem">Welcome back,</div>
        <h2 style="font-size:1.3rem">{{ auth.profile.name }}</h2>
        <span class="badge mt-8">{{ auth.profile.icon }} {{ auth.profile.label }}</span>
      </div>
      <div class="society-tag">{{ data.society.name }}</div>
    </div>

    <!-- Role-specific stat cards -->
    <div class="grid grid-2 grid-3-md mb-16">
      <template v-if="role === ROLES.SECRETARY || role === ROLES.COMMITTEE">
        <StatCard icon="💰" :value="inrShort(data.collectionStats.collected)" label="Maintenance collected" :sub="`${collectionPct}% of expected`" tone="success" />
        <StatCard icon="🧾" :value="inrShort(data.totalExpenses)" label="Expenses (this period)" tone="warn" />
        <StatCard icon="🛠️" :value="data.openComplaints.length" label="Open complaints" tone="danger" />
        <StatCard icon="👥" :value="data.collectionStats.defaulters" label="Defaulters" tone="info" />
      </template>

      <template v-else-if="role === ROLES.TREASURER">
        <StatCard icon="💰" :value="inrShort(data.collectionStats.collected)" label="Collected" tone="success" />
        <StatCard icon="🧾" :value="inrShort(data.totalExpenses)" label="Total expenses" tone="warn" />
        <StatCard icon="👥" :value="data.collectionStats.defaulters" label="Pending defaulters" tone="danger" />
        <StatCard icon="📈" :value="`${collectionPct}%`" label="Collection rate" tone="info" />
      </template>

      <template v-else-if="role === ROLES.SECURITY">
        <StatCard icon="🚪" :value="data.visitorsAwaiting.length" label="Visitors awaiting" tone="warn" />
        <StatCard icon="👤" :value="data.visitors.length" label="Visitors today" tone="primary" />
        <StatCard icon="📦" :value="data.couriers.filter(c => c.status === 'at-gate').length" label="Couriers at gate" tone="info" />
        <StatCard icon="🛡️" :value="data.staff.filter(s => s.role === 'Security' && s.present).length" label="Guards on duty" tone="success" />
      </template>

      <template v-else>
        <StatCard icon="💳" :value="inr(data.pendingDuesTotal)" label="Maintenance due" :sub="data.pendingDues.length ? `Due ${data.pendingDues[0].dueDate}` : 'All clear'" :tone="data.pendingDues.length ? 'danger' : 'success'" />
        <StatCard icon="🛠️" :value="data.complaints.filter(c => c.flat === auth.profile.flat).length" label="My complaints" tone="warn" />
        <StatCard icon="🚪" :value="data.preApprovals.length" label="Pre-approved visitors" tone="info" />
        <StatCard icon="🗳️" :value="data.polls.filter(p => p.status === 'open').length" label="Open polls" tone="primary" />
      </template>
    </div>

    <!-- Quick actions -->
    <h3 class="card-title mb-8">Quick actions</h3>
    <div class="grid grid-2 grid-3-md mb-16">
      <button v-for="qa in quickActions" :key="qa.label" class="card qa" @click="router.push(qa.to)">
        <span class="qa-ico">{{ qa.icon }}</span>
        <span class="qa-label">{{ qa.label }}</span>
      </button>
    </div>

    <!-- Latest announcement -->
    <h3 class="card-title mb-8">Latest announcement</h3>
    <div v-if="data.announcements[0]" class="card" @click="router.push('/announcements')" style="cursor:pointer">
      <div class="row-between">
        <strong>{{ data.announcements[0].title }}</strong>
        <span v-if="data.announcements[0].pinned" class="badge badge-warn">📌 Pinned</span>
      </div>
      <p class="muted mt-8" style="font-size:0.9rem">{{ data.announcements[0].body }}</p>
      <div class="faint mt-8" style="font-size:0.76rem">{{ data.announcements[0].date }} · {{ data.announcements[0].author }}</div>
    </div>
  </div>
</template>

<style scoped>
.welcome { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; background: linear-gradient(135deg, #eef2ff, #fff); }
.society-tag { font-size: 0.78rem; font-weight: 600; color: var(--c-primary); background: #fff; border: 1px solid var(--c-border); padding: 4px 10px; border-radius: 999px; }
.qa { display: flex; flex-direction: column; gap: 8px; align-items: flex-start; border: none; text-align: left; cursor: pointer; transition: transform .05s, box-shadow .15s; }
.qa:hover { box-shadow: var(--shadow); }
.qa:active { transform: scale(0.98); }
.qa-ico { font-size: 1.5rem; }
.qa-label { font-weight: 600; font-size: 0.9rem; }
</style>
