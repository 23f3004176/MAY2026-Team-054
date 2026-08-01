<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { gsap } from 'gsap'
import { useAuthStore } from '@/stores/auth'
import { useDataStore } from '@/stores/data'
import { ROLES } from '@/config/roles'
import { inr, inrShort } from '@/utils/format'
import StatCard from '@/components/StatCard.vue'
import IconSymbol from '@/components/IconSymbol.vue'
import BlurText from '@/components/motion/BlurText.vue'
import GlareHover from '@/components/motion/GlareHover.vue'
import ScrollFloat from '@/components/motion/ScrollFloat.vue'
import ShinyText from '@/components/motion/ShinyText.vue'
import SplitText from '@/components/motion/SplitText.vue'

const router = useRouter()
const auth = useAuthStore()
const data = useDataStore()
const dashboardRef = ref(null)

const role = computed(() => auth.role || ROLES.RESIDENT)
const profile = computed(() => auth.profile || {})
const collectionPct = computed(() =>
  Math.round((data.collectionStats.collected / data.collectionStats.expected) * 100))
const collectionGap = computed(() =>
  Math.max(data.collectionStats.expected - data.collectionStats.collected, 0))
const residentComplaints = computed(() =>
  data.complaints.filter((complaint) => complaint.flat === profile.value.flat))
const openPolls = computed(() => data.polls.filter((poll) => poll.status === 'open'))
const activeWork = computed(() => data.workItems.filter((item) => item.status !== 'done'))
const pinnedAnnouncements = computed(() => data.announcements.filter((item) => item.pinned))
const flaggedExpenses = computed(() => data.expenses.filter((expense) => expense.flagged))
const visitorsInside = computed(() => data.visitors.filter((visitor) => visitor.status === 'inside'))
const couriersAtGate = computed(() => data.couriers.filter((courier) => courier.status === 'at-gate'))
const guardsOnDuty = computed(() =>
  data.staff.filter((member) => member.role === 'Security' && member.present))
const staffAttendancePct = computed(() =>
  Math.round((data.staff.filter((member) => member.present).length / data.staff.length) * 100))

const roleConfig = computed(() => {
  const map = {
    [ROLES.RESIDENT]: {
      label: 'Resident home',
      tone: 'resident',
      headline: 'Your society tasks, already sorted.',
      copy: 'Pay dues, track open complaints, pre-approve visitors, and catch up on community decisions without hunting through messages.',
      primary: { label: 'Pay maintenance', icon: 'payment', to: '/pay' },
      secondary: { label: 'Raise complaint', icon: 'complaint', to: '/complaints' },
      focusTitle: 'Home attention',
      sideTitle: 'Community pulse',
    },
    [ROLES.SECRETARY]: {
      label: 'Secretary console',
      tone: 'secretary',
      headline: 'A control room for follow-ups, notices, and work.',
      copy: 'Escalations, collections, staff attendance, and pinned notices stay in one calm operating view.',
      primary: { label: 'Review complaints', icon: 'complaint', to: '/complaints' },
      secondary: { label: 'Generate report', icon: 'document', to: '/ai/reports' },
      focusTitle: 'Admin attention',
      sideTitle: 'Operations pulse',
    },
    [ROLES.TREASURER]: {
      label: 'Finance desk',
      tone: 'treasurer',
      headline: 'Collections and expenses without spreadsheet drift.',
      copy: 'See cash collected, defaulters, flagged expenses, and forecast entry points before the next finance review.',
      primary: { label: 'Add expense', icon: 'expense', to: '/expenses' },
      secondary: { label: 'Scan receipt', icon: 'receipt', to: '/ai/receipt' },
      focusTitle: 'Finance attention',
      sideTitle: 'Expense intelligence',
    },
    [ROLES.SECURITY]: {
      label: 'Gate desk',
      tone: 'security',
      headline: 'Fast verification for a busy gate.',
      copy: 'Pending OTPs, visitors inside, courier handoffs, and on-duty guards stay visible for the current shift.',
      primary: { label: 'Verify visitor', icon: 'security', to: '/visitors' },
      secondary: { label: 'Log courier', icon: 'courier', to: '/courier' },
      focusTitle: 'Gate queue',
      sideTitle: 'Shift pulse',
    },
    [ROLES.COMMITTEE]: {
      label: 'Committee oversight',
      tone: 'committee',
      headline: 'Decision signals before the meeting starts.',
      copy: 'Finance health, open polls, work progress, forecasts, and reports are framed for governance review.',
      primary: { label: 'Open reports', icon: 'document', to: '/ai/reports' },
      secondary: { label: 'Review work', icon: 'work', to: '/work' },
      focusTitle: 'Governance snapshot',
      sideTitle: 'Decision queue',
    },
  }

  return map[role.value] || map[ROLES.RESIDENT]
})

const statCards = computed(() => {
  const map = {
    [ROLES.RESIDENT]: [
      {
        icon: 'payment',
        value: inr(data.pendingDuesTotal),
        label: 'Maintenance due',
        sub: data.pendingDues.length ? `Due ${data.pendingDues[0].dueDate}` : 'All dues clear',
        tone: data.pendingDues.length ? 'danger' : 'success',
      },
      { icon: 'complaint', value: residentComplaints.value.length, label: 'My complaints', sub: `${residentComplaints.value.filter((item) => item.status !== 'resolved').length} active`, tone: 'warn' },
      { icon: 'visitor', value: data.preApprovals.length, label: 'Visitor passes', sub: 'Ready for gate scan', tone: 'info' },
      { icon: 'poll', value: openPolls.value.length, label: 'Open polls', sub: 'Awaiting resident vote', tone: 'primary' },
    ],
    [ROLES.SECRETARY]: [
      { icon: 'complaint', value: data.openComplaints.length, label: 'Open complaints', sub: `${data.openComplaints.filter((item) => item.priority === 'high').length} high priority`, tone: 'danger' },
      { icon: 'cash', value: `${collectionPct.value}%`, label: 'Collection status', sub: `${inrShort(data.collectionStats.collected)} received`, tone: 'success' },
      { icon: 'staff', value: `${staffAttendancePct.value}%`, label: 'Staff attendance', sub: `${data.staff.filter((member) => member.present).length} of ${data.staff.length} present`, tone: 'info' },
      { icon: 'work', value: activeWork.value.length, label: 'Active work items', sub: 'Vendor follow-ups', tone: 'warn' },
    ],
    [ROLES.TREASURER]: [
      { icon: 'cash', value: inrShort(data.collectionStats.collected), label: 'Collected amount', sub: `${collectionPct.value}% collection rate`, tone: 'success' },
      { icon: 'expense', value: inrShort(data.totalExpenses), label: 'Total expenses', sub: `${data.expenses.length} recorded items`, tone: 'warn' },
      { icon: 'visitors', value: data.collectionStats.defaulters, label: 'Defaulters', sub: 'Need payment follow-up', tone: 'danger' },
      { icon: 'forecast', value: '4 wks', label: 'Cash runway', sub: 'Based on mock forecast', tone: 'info' },
    ],
    [ROLES.SECURITY]: [
      { icon: 'security', value: data.visitorsAwaiting.length, label: 'Awaiting OTP', sub: 'Needs verification', tone: 'warn' },
      { icon: 'visitor', value: visitorsInside.value.length, label: 'Visitors inside', sub: 'Currently active', tone: 'primary' },
      { icon: 'courier', value: couriersAtGate.value.length, label: 'Couriers at gate', sub: 'Pending handoff', tone: 'info' },
      { icon: 'guard', value: guardsOnDuty.value.length, label: 'Guards on duty', sub: 'Day shift coverage', tone: 'success' },
    ],
    [ROLES.COMMITTEE]: [
      { icon: 'finance', value: `${collectionPct.value}%`, label: 'Finance health', sub: `${data.collectionStats.defaulters} defaulters`, tone: 'success' },
      { icon: 'poll', value: openPolls.value.length, label: 'Open polls', sub: 'Community decisions', tone: 'primary' },
      { icon: 'work', value: `${Math.round(activeWork.value.reduce((sum, item) => sum + item.progress, 0) / Math.max(activeWork.value.length, 1))}%`, label: 'Work progress', sub: `${activeWork.value.length} active projects`, tone: 'warn' },
      { icon: 'forecast', value: 'Stable', label: 'Forecast summary', sub: 'Expenses within plan', tone: 'info' },
    ],
  }

  return map[role.value] || map[ROLES.RESIDENT]
})

const quickActions = computed(() => {
  const map = {
    [ROLES.RESIDENT]: [
      { icon: 'payment', label: 'Pay maintenance', caption: 'Clear current dues', to: '/pay' },
      { icon: 'complaint', label: 'Raise complaint', caption: 'Route to the right vendor', to: '/complaints' },
      { icon: 'visitor', label: 'Pre-approve visitor', caption: 'Create a gate pass', to: '/preapprove' },
      { icon: 'poll', label: 'Vote in polls', caption: 'Review open decisions', to: '/polls' },
    ],
    [ROLES.SECRETARY]: [
      { icon: 'announcement', label: 'Post announcement', caption: 'Notify residents', to: '/announcements' },
      { icon: 'complaint', label: 'Review complaints', caption: 'Assign and update', to: '/complaints' },
      { icon: 'finance', label: 'View finances', caption: 'Collections and expenses', to: '/finance' },
      { icon: 'document', label: 'Generate reports', caption: 'MoM and summaries', to: '/ai/reports' },
    ],
    [ROLES.TREASURER]: [
      { icon: 'expense', label: 'Add expense', caption: 'Record with category', to: '/expenses' },
      { icon: 'receipt', label: 'Scan receipt', caption: 'AI capture preview', to: '/ai/receipt' },
      { icon: 'forecast', label: 'View forecast', caption: 'Runway and trends', to: '/ai/forecast' },
      { icon: 'document', label: 'Generate report', caption: 'Finance summary', to: '/ai/reports' },
    ],
    [ROLES.SECURITY]: [
      { icon: 'security', label: 'Verify visitor', caption: 'Check OTP at gate', to: '/visitors' },
      { icon: 'courier', label: 'Log courier', caption: 'Add package handoff', to: '/courier' },
      { icon: 'visitors', label: 'Open visitor list', caption: 'Inside and pending', to: '/visitors' },
    ],
    [ROLES.COMMITTEE]: [
      { icon: 'finance', label: 'Finance review', caption: 'Collections and defaulters', to: '/finance' },
      { icon: 'poll', label: 'Polls', caption: 'Community decisions', to: '/polls' },
      { icon: 'work', label: 'Work progress', caption: 'Vendor updates', to: '/work' },
      { icon: 'document', label: 'Reports', caption: 'MoM and exports', to: '/ai/reports' },
    ],
  }

  return map[role.value] || []
})

const latestAnnouncement = computed(() => data.announcements[0])

function go(to) {
  router.push(to)
}

function statusClass(status) {
  return {
    open: 'badge-danger',
    awaiting: 'badge-warn',
    verified: 'badge-info',
    inside: 'badge-success',
    'in-progress': 'badge-warn',
    resolved: 'badge-success',
    pending: 'badge-warn',
    paid: 'badge-success',
    'at-gate': 'badge-info',
    collected: 'badge-success',
    done: 'badge-success',
  }[status] || 'badge-muted'
}

function statusLabel(status) {
  return String(status || '').replace(/-/g, ' ')
}

onMounted(() => {
  data.loadFinance().catch(() => {})
  data.loadSecurity().catch(() => {})
  data.loadComplaints().catch(() => {})
  data.loadCommunity().catch(() => {})
  data.loadOperations().catch(() => {})

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

  gsap.from(dashboardRef.value?.querySelectorAll('[data-reveal]') || [], {
    y: 10,
    opacity: 0,
    duration: 0.24,
    ease: 'power2.out',
    stagger: 0.035,
  })
})
</script>

<template>
  <div class="dashboard-page" ref="dashboardRef">
    <section class="dashboard-hero" :class="`tone-${roleConfig.tone}`" data-reveal>
      <div class="hero-copy">
        <span class="role-pill">
          <IconSymbol :name="profile.icon" :size="16" />
          <ShinyText
            :text="roleConfig.label"
            color="var(--c-primary)"
            shine-color="#0ea5a4"
            :speed="3.6"
            :delay="0.2"
            pause-on-hover
          />
        </span>
        <SplitText
          :key="roleConfig.headline"
          tag="h1"
          class="dashboard-title"
          :text="roleConfig.headline"
          :delay="42"
          :duration="0.46"
          ease="power3.out"
          split-type="words"
          root-margin="0px"
        />
        <BlurText
          :key="roleConfig.copy"
          as="p"
          class="dashboard-copy"
          :text="roleConfig.copy"
          :delay="34"
          :step-duration="0.28"
          direction="bottom"
        />
        <div class="hero-actions">
          <button class="btn btn-primary" type="button" @click="go(roleConfig.primary.to)">
            <IconSymbol :name="roleConfig.primary.icon" :size="17" />
            {{ roleConfig.primary.label }}
          </button>
          <button class="btn btn-ghost" type="button" @click="go(roleConfig.secondary.to)">
            <IconSymbol :name="roleConfig.secondary.icon" :size="17" />
            {{ roleConfig.secondary.label }}
          </button>
        </div>
      </div>

      <aside class="hero-context" aria-label="Signed in profile">
        <span>{{ data.society.name }}</span>
        <strong>{{ profile.name }}</strong>
        <small>{{ profile.flat }} · {{ profile.label }}</small>
        <div
          class="profile-meter"
          role="progressbar"
          aria-label="Society collection health"
          :aria-valuenow="collectionPct"
          aria-valuemin="0"
          aria-valuemax="100"
        >
          <span :style="{ width: `${Math.min(collectionPct, 100)}%` }"></span>
        </div>
        <em>{{ collectionPct }}% society collection health</em>
      </aside>
    </section>

    <section class="stats-grid" aria-label="Role dashboard metrics" data-reveal>
      <StatCard
        v-for="stat in statCards"
        :key="stat.label"
        :icon="stat.icon"
        :value="stat.value"
        :label="stat.label"
        :sub="stat.sub"
        :tone="stat.tone"
      />
    </section>

    <section class="quick-actions" aria-labelledby="quick-actions-title" data-reveal>
      <div class="section-head">
        <div>
          <ScrollFloat
            id="quick-actions-title"
            as="h3"
            class="quick-actions-title"
            text="Quick actions"
            :animation-duration="0.7"
            :stagger="0.018"
            scroll-start="top 96%"
            scroll-end="bottom 76%"
          />
          <p>Most likely next steps for this role.</p>
        </div>
        <span>{{ quickActions.length }} shortcuts</span>
      </div>

      <div class="action-grid">
        <GlareHover
          v-for="action in quickActions"
          :key="action.label"
          as="button"
          type="button"
          class="action-card"
          width="100%"
          height="auto"
          background="#ffffff"
          border-radius="14px"
          border-color="var(--c-border)"
          glare-color="#ffffff"
          :glare-opacity="0.64"
          :glare-size="310"
          :transition-duration="720"
          @click="go(action.to)"
        >
          <span class="action-icon"><IconSymbol :name="action.icon" :size="21" /></span>
          <span class="action-copy">
            <strong>{{ action.label }}</strong>
            <small>{{ action.caption }}</small>
          </span>
          <IconSymbol name="chevron" :size="17" />
        </GlareHover>
      </div>
    </section>

    <section class="role-layout" data-reveal>
      <div class="focus-panel">
        <div class="panel-title">
          <h3>{{ roleConfig.focusTitle }}</h3>
          <span class="badge badge-info">{{ profile.label }}</span>
        </div>

        <template v-if="role === ROLES.RESIDENT">
          <div class="resident-stack">
            <article v-for="due in data.pendingDues" :key="due.id" class="attention-row">
              <span class="attention-icon tone-danger"><IconSymbol name="payment" :size="18" /></span>
              <span class="attention-copy">
                <strong>{{ due.month }} maintenance</strong>
                <small>{{ inr(due.amount) }} due on {{ due.dueDate }}</small>
              </span>
              <button class="btn btn-sm btn-primary" type="button" @click="go('/pay')">Pay</button>
            </article>
            <article v-if="!data.pendingDues.length" class="empty-panel">
              <IconSymbol name="success" :size="22" />
              <span>All maintenance dues are clear.</span>
            </article>

            <article v-for="complaint in residentComplaints.slice(0, 2)" :key="complaint.id" class="attention-row">
              <span class="attention-icon tone-warn"><IconSymbol name="complaint" :size="18" /></span>
              <span class="attention-copy">
                <strong>{{ complaint.title }}</strong>
                <small>{{ complaint.assignee || 'Awaiting assignment' }}</small>
              </span>
              <span class="badge" :class="statusClass(complaint.status)">{{ statusLabel(complaint.status) }}</span>
            </article>
          </div>
        </template>

        <template v-else-if="role === ROLES.SECRETARY">
          <div class="operations-list">
            <article v-for="complaint in data.openComplaints.slice(0, 3)" :key="complaint.id" class="attention-row">
              <span class="attention-icon tone-danger"><IconSymbol name="complaint" :size="18" /></span>
              <span class="attention-copy">
                <strong>{{ complaint.title }}</strong>
                <small>{{ complaint.flat }} · {{ complaint.assignee || 'Needs assignment' }}</small>
              </span>
              <span class="badge" :class="statusClass(complaint.status)">{{ statusLabel(complaint.status) }}</span>
            </article>
          </div>
          <div class="mini-grid">
            <div class="mini-panel">
              <span>Collection</span>
              <strong>{{ collectionPct }}%</strong>
              <div
                class="progress"
                role="progressbar"
                aria-label="Collection progress"
                :aria-valuenow="collectionPct"
                aria-valuemin="0"
                aria-valuemax="100"
              ><span :style="{ width: `${collectionPct}%` }"></span></div>
            </div>
            <div class="mini-panel">
              <span>Staff present</span>
              <strong>{{ staffAttendancePct }}%</strong>
              <div
                class="progress"
                role="progressbar"
                aria-label="Staff attendance progress"
                :aria-valuenow="staffAttendancePct"
                aria-valuemin="0"
                aria-valuemax="100"
              ><span :style="{ width: `${staffAttendancePct}%` }"></span></div>
            </div>
          </div>
        </template>

        <template v-else-if="role === ROLES.TREASURER">
          <div class="finance-ledger">
            <article class="finance-row">
              <span>
                <strong>Expected this month</strong>
                <small>{{ data.society.occupied }} occupied flats</small>
              </span>
              <strong>{{ inrShort(data.collectionStats.expected) }}</strong>
            </article>
            <article class="finance-row">
              <span>
                <strong>Collected so far</strong>
                <small>{{ collectionPct }}% collection rate</small>
              </span>
              <strong>{{ inrShort(data.collectionStats.collected) }}</strong>
            </article>
            <article class="finance-row">
              <span>
                <strong>Collection gap</strong>
                <small>{{ data.collectionStats.defaulters }} flats still need follow-up</small>
              </span>
              <strong>{{ inrShort(collectionGap) }}</strong>
            </article>
            <article class="finance-row">
              <span>
                <strong>Expenses recorded</strong>
                <small>{{ flaggedExpenses.length }} flagged for review</small>
              </span>
              <strong>{{ inrShort(data.totalExpenses) }}</strong>
            </article>
          </div>
          <div class="category-list" aria-label="Expense categories">
            <div v-for="item in data.expenseByCategory.slice(0, 4)" :key="item.category" class="category-row">
              <span>{{ item.category }}</span>
              <div
                class="bar"
                role="progressbar"
                :aria-label="`${item.category} expense share`"
                :aria-valuenow="Math.round((item.amount / data.totalExpenses) * 100)"
                aria-valuemin="0"
                aria-valuemax="100"
              ><span :style="{ width: `${Math.max(12, Math.round((item.amount / data.totalExpenses) * 100))}%` }"></span></div>
              <strong>{{ inrShort(item.amount) }}</strong>
            </div>
          </div>
        </template>

        <template v-else-if="role === ROLES.SECURITY">
          <div class="gate-list">
            <article v-for="visitor in data.visitorsAwaiting" :key="visitor.id" class="attention-row">
              <span class="attention-icon tone-warn"><IconSymbol name="security" :size="18" /></span>
              <span class="attention-copy">
                <strong>{{ visitor.name }}</strong>
                <small>{{ visitor.flat }} · {{ visitor.purpose }} · {{ visitor.time }}</small>
              </span>
              <span class="badge badge-warn">OTP</span>
            </article>
            <article v-if="!data.visitorsAwaiting.length" class="empty-panel">
              <IconSymbol name="success" :size="22" />
              <span>No visitors are waiting at the gate.</span>
            </article>
            <article v-for="courier in couriersAtGate" :key="courier.id" class="attention-row">
              <span class="attention-icon tone-info"><IconSymbol name="courier" :size="18" /></span>
              <span class="attention-copy">
                <strong>{{ courier.company }}</strong>
                <small>{{ courier.flat }} · {{ courier.time }}</small>
              </span>
              <span class="badge badge-info">At gate</span>
            </article>
          </div>
        </template>

        <template v-else>
          <div class="governance-grid">
            <article class="decision-card">
              <span class="attention-icon tone-success"><IconSymbol name="finance" :size="18" /></span>
              <strong>{{ inrShort(data.collectionStats.collected) }} collected</strong>
              <small>{{ data.collectionStats.defaulters }} flats pending payment follow-up.</small>
            </article>
            <article class="decision-card">
              <span class="attention-icon tone-warn"><IconSymbol name="poll" :size="18" /></span>
              <strong>{{ openPolls.length }} open polls</strong>
              <small>{{ openPolls[0]?.question || 'No open community decisions.' }}</small>
            </article>
            <article class="decision-card">
              <span class="attention-icon tone-info"><IconSymbol name="forecast" :size="18" /></span>
              <strong>Stable runway</strong>
              <small>Forecast stays healthy if collection remains above 88%.</small>
            </article>
          </div>
        </template>
      </div>

      <aside class="side-panel">
        <div class="panel-title">
          <h3>{{ roleConfig.sideTitle }}</h3>
          <button class="ghost-link" type="button" @click="go('/announcements')">
            View all
            <IconSymbol name="chevron" :size="15" />
          </button>
        </div>

        <template v-if="role === ROLES.RESIDENT">
          <article v-if="latestAnnouncement" class="notice-row">
            <span class="attention-icon tone-info"><IconSymbol name="announcement" :size="18" /></span>
            <span>
              <strong>{{ latestAnnouncement.title }}</strong>
              <small>{{ latestAnnouncement.date }} · {{ latestAnnouncement.author }}</small>
            </span>
          </article>
          <article v-for="poll in openPolls.slice(0, 2)" :key="poll.id" class="compact-row">
            <span>{{ poll.question }}</span>
            <strong>{{ poll.closes }}</strong>
          </article>
          <article v-for="pass in data.preApprovals.slice(0, 2)" :key="pass.id" class="notice-row">
            <span class="attention-icon tone-success"><IconSymbol name="visitorApproved" :size="18" /></span>
            <span>
              <strong>{{ pass.name }}</strong>
              <small>{{ pass.code }} · valid until {{ pass.validUntil }}</small>
            </span>
          </article>
        </template>

        <template v-else-if="role === ROLES.SECRETARY">
          <article v-for="member in data.staff.slice(0, 4)" :key="member.id" class="compact-row">
            <span>{{ member.name }}</span>
            <strong :class="{ ok: member.present }">{{ member.present ? 'Present' : 'Away' }}</strong>
          </article>
          <article v-for="work in activeWork.slice(0, 2)" :key="work.id" class="work-row">
            <div class="row-between">
              <strong>{{ work.title }}</strong>
              <span>{{ work.progress }}%</span>
            </div>
            <div
              class="progress"
              role="progressbar"
              :aria-label="`${work.title} progress`"
              :aria-valuenow="work.progress"
              aria-valuemin="0"
              aria-valuemax="100"
            ><span :style="{ width: `${work.progress}%` }"></span></div>
            <small>{{ work.vendor }} · due {{ work.due }}</small>
          </article>
          <article v-for="item in pinnedAnnouncements" :key="item.id" class="notice-row">
            <span class="attention-icon tone-warn"><IconSymbol name="pin" :size="18" /></span>
            <span>
              <strong>{{ item.title }}</strong>
              <small>{{ item.date }}</small>
            </span>
          </article>
        </template>

        <template v-else-if="role === ROLES.TREASURER">
          <article v-for="expense in flaggedExpenses" :key="expense.id" class="notice-row">
            <span class="attention-icon tone-danger"><IconSymbol name="error" :size="18" /></span>
            <span>
              <strong>{{ expense.title }}</strong>
              <small>{{ expense.vendor }} · {{ inr(expense.amount) }}</small>
            </span>
          </article>
          <article v-if="!flaggedExpenses.length" class="empty-panel">
            <IconSymbol name="success" :size="22" />
            <span>No expenses are flagged.</span>
          </article>
          <article class="compact-row">
            <span>AI categorized</span>
            <strong>{{ data.expenses.filter((expense) => expense.aiCategorized).length }}/{{ data.expenses.length }}</strong>
          </article>
        </template>

        <template v-else-if="role === ROLES.SECURITY">
          <article v-for="visitor in visitorsInside" :key="visitor.id" class="compact-row">
            <span>{{ visitor.name }}</span>
            <strong>{{ visitor.flat }}</strong>
          </article>
          <article class="checklist-row">
            <span class="attention-icon tone-info"><IconSymbol name="tasks" :size="18" /></span>
            <div>
              <strong>Shift checklist</strong>
              <small>Verify OTPs, log courier handoffs, and mark entries inside.</small>
            </div>
          </article>
          <article v-for="guard in guardsOnDuty" :key="guard.id" class="notice-row">
            <span class="attention-icon tone-success"><IconSymbol name="shield" :size="18" /></span>
            <span>
              <strong>{{ guard.name }}</strong>
              <small>{{ guard.shift }} shift · on duty</small>
            </span>
          </article>
        </template>

        <template v-else>
          <article class="checklist-row">
            <span class="attention-icon tone-info"><IconSymbol name="report" :size="18" /></span>
            <div>
              <strong>Report packet ready</strong>
              <small>Finance, work progress, and poll signals can be consolidated for the next meeting.</small>
            </div>
          </article>
          <article v-for="work in activeWork" :key="work.id" class="work-row">
            <div class="row-between">
              <strong>{{ work.title }}</strong>
              <span>{{ work.progress }}%</span>
            </div>
            <div
              class="progress"
              role="progressbar"
              :aria-label="`${work.title} progress`"
              :aria-valuenow="work.progress"
              aria-valuemin="0"
              aria-valuemax="100"
            ><span :style="{ width: `${work.progress}%` }"></span></div>
            <small>{{ work.vendor }} · due {{ work.due }}</small>
          </article>
          <button class="btn btn-primary btn-block" type="button" @click="go('/ai/reports')">
            <IconSymbol name="document" :size="17" />
            Open reports
          </button>
        </template>
      </aside>
    </section>
  </div>
</template>

<style scoped>
.dashboard-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.dashboard-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
  overflow: hidden;
  border-radius: 16px;
  padding: 18px;
  color: var(--c-text);
  background:
    radial-gradient(circle at 96% 0%, color-mix(in oklch, var(--hero-accent), white 38%) 0, transparent 30%),
    linear-gradient(135deg, color-mix(in oklch, var(--hero-soft), white 34%), var(--c-surface));
}

.tone-resident { --hero-accent: var(--c-primary); --hero-soft: var(--c-primary-soft); }
.tone-secretary { --hero-accent: var(--c-info); --hero-soft: var(--c-info-soft); }
.tone-treasurer { --hero-accent: var(--c-success); --hero-soft: var(--c-success-soft); }
.tone-security { --hero-accent: var(--c-warn); --hero-soft: var(--c-warn-soft); }
.tone-committee { --hero-accent: var(--c-accent); --hero-soft: var(--c-accent-soft); }

.hero-copy {
  min-width: 0;
}

.role-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.dashboard-title {
  display: block;
  max-width: 760px;
  margin-top: 12px;
  font-size: 1.65rem;
  letter-spacing: 0;
}

.dashboard-copy {
  max-width: 720px;
  margin: 8px 0 0;
  color: var(--c-text-soft);
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 16px;
}

.hero-context {
  display: grid;
  align-content: center;
  gap: 4px;
  border-radius: 14px;
  padding: 14px;
  background: rgba(255,255,255,0.74);
}

.hero-context span,
.hero-context small,
.hero-context em {
  color: var(--c-text-soft);
  font-size: 0.78rem;
  font-style: normal;
  font-weight: 700;
}

.hero-context strong {
  font-size: 1.02rem;
}

.profile-meter,
.bar,
.progress {
  overflow: hidden;
  border-radius: 999px;
  background: color-mix(in oklch, var(--c-border), white 44%);
}

.profile-meter {
  height: 8px;
  margin-top: 9px;
}

.profile-meter span,
.bar span,
.progress span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: var(--c-primary);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.quick-actions,
.focus-panel,
.side-panel {
  min-width: 0;
  border: 1px solid var(--c-border);
  border-radius: 16px;
  padding: 16px;
  background: var(--c-surface);
}

.section-head,
.panel-title {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}

.section-head h3,
.panel-title h3 {
  font-size: 1rem;
}

.quick-actions-title {
  letter-spacing: 0;
}

.section-head p {
  margin: 3px 0 0;
  color: var(--c-text-soft);
  font-size: 0.86rem;
}

.section-head > span {
  color: var(--c-text-faint);
  font-size: 0.78rem;
  font-weight: 800;
  white-space: nowrap;
}

.action-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 10px;
}

.action-card {
  display: grid;
  grid-template-columns: 42px minmax(0, 1fr) 18px;
  align-items: center;
  gap: 12px;
  min-height: 70px;
  border: 1px solid var(--c-border);
  border-radius: 14px;
  padding: 10px;
  color: var(--c-text);
  background: #fff;
  text-align: left;
  transition: transform .12s ease, border-color .18s ease, background .18s ease;
}

.action-card:hover {
  transform: translateY(-1px);
  border-color: color-mix(in oklch, var(--c-primary), white 30%);
  background: var(--c-primary-soft);
}

.action-card:active {
  transform: scale(0.99);
}

.action-icon,
.attention-icon {
  display: grid;
  place-items: center;
  flex: none;
  width: 42px;
  height: 42px;
  border-radius: 12px;
  color: var(--c-primary);
  background: var(--c-primary-soft);
}

.attention-icon {
  width: 38px;
  height: 38px;
}

.tone-danger { color: var(--c-danger); background: var(--c-danger-soft); }
.tone-warn { color: var(--c-warn); background: var(--c-warn-soft); }
.tone-info { color: var(--c-info); background: var(--c-info-soft); }
.tone-success { color: var(--c-success); background: var(--c-success-soft); }

.action-copy strong,
.action-copy small,
.attention-copy strong,
.attention-copy small,
.notice-row strong,
.notice-row small {
  display: block;
}

.action-copy small,
.attention-copy small,
.notice-row small,
.work-row small {
  color: var(--c-text-soft);
  font-size: 0.78rem;
}

.role-layout {
  min-width: 0;
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 14px;
}

.resident-stack,
.operations-list,
.finance-ledger,
.gate-list {
  display: grid;
  gap: 10px;
}

.attention-row,
.notice-row,
.compact-row,
.finance-row,
.checklist-row,
.work-row {
  display: flex;
  align-items: center;
  gap: 12px;
  border-radius: 14px;
  padding: 12px;
  background: var(--c-surface-muted);
}

.attention-row .badge {
  margin-left: auto;
  text-transform: capitalize;
}

.attention-copy {
  min-width: 0;
}

.attention-copy strong {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.empty-panel {
  display: flex;
  align-items: center;
  gap: 10px;
  border-radius: 14px;
  padding: 14px;
  color: var(--c-success);
  background: var(--c-success-soft);
  font-weight: 800;
}

.mini-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin-top: 12px;
}

.mini-panel {
  display: grid;
  gap: 8px;
  border-radius: 14px;
  padding: 12px;
  background: var(--c-surface-muted);
}

.mini-panel span,
.compact-row span {
  color: var(--c-text-soft);
  font-size: 0.82rem;
  font-weight: 700;
}

.mini-panel strong {
  font-size: 1.3rem;
}

.finance-row,
.compact-row {
  justify-content: space-between;
}

.finance-row > span {
  display: grid;
  gap: 2px;
  min-width: 0;
}

.finance-row > span strong,
.finance-row > span small {
  display: block;
}

.finance-row > span small {
  color: var(--c-text-soft);
  font-size: 0.78rem;
}

.finance-row > strong,
.compact-row strong {
  white-space: nowrap;
}

.category-list {
  display: grid;
  gap: 10px;
  margin-top: 12px;
}

.category-row {
  display: grid;
  grid-template-columns: 92px minmax(70px, 1fr) auto;
  align-items: center;
  gap: 10px;
  color: var(--c-text-soft);
  font-size: 0.8rem;
  font-weight: 800;
}

.bar,
.progress {
  height: 8px;
}

.gate-list .attention-row:first-child,
.resident-stack .attention-row:first-child {
  background: color-mix(in oklch, var(--c-warn-soft), white 28%);
}

.governance-grid {
  display: grid;
  gap: 10px;
}

.decision-card {
  display: grid;
  gap: 8px;
  border-radius: 14px;
  padding: 14px;
  background: var(--c-surface-muted);
}

.decision-card .attention-icon {
  margin-bottom: 2px;
}

.decision-card small {
  color: var(--c-text-soft);
}

.side-panel {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.ghost-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  border: none;
  background: transparent;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.notice-row {
  align-items: flex-start;
}

.checklist-row {
  align-items: flex-start;
  color: var(--c-text);
}

.checklist-row strong,
.checklist-row small {
  display: block;
}

.checklist-row small {
  color: var(--c-text-soft);
  font-size: 0.78rem;
}

.compact-row strong.ok {
  color: var(--c-success);
}

.work-row {
  display: grid;
  align-items: stretch;
}

.work-row .row-between {
  align-items: baseline;
}

.work-row .row-between span {
  color: var(--c-primary);
  font-weight: 800;
}

@media (max-width: 520px) {
  .stats-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .attention-row {
    align-items: flex-start;
    flex-wrap: wrap;
  }

  .attention-row .badge,
  .attention-row .btn {
    margin-left: 50px;
  }
}

@media (min-width: 760px) {
  .dashboard-hero {
    grid-template-columns: minmax(0, 1fr) minmax(220px, 0.32fr);
    padding: 22px;
  }

  .dashboard-title {
    font-size: 2rem;
  }

  .stats-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }

  .action-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .role-layout {
    grid-template-columns: minmax(0, 1.4fr) minmax(280px, 0.6fr);
  }
}

@media (min-width: 1080px) {
  .action-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}

@media (prefers-reduced-motion: reduce) {
  .action-card {
    transition: none;
  }
}
</style>
