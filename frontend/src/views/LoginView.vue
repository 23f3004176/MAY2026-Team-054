<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { gsap } from 'gsap'
import { useAuthStore } from '@/stores/auth'
import { ROLES, ROLE_META } from '@/config/roles'
import IconSymbol from '@/components/IconSymbol.vue'
import BlurText from '@/components/motion/BlurText.vue'
import GlareHover from '@/components/motion/GlareHover.vue'
import ShinyText from '@/components/motion/ShinyText.vue'
import SplitText from '@/components/motion/SplitText.vue'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const roles = Object.values(ROLES)
const heroRef = ref(null)
const rolesRef = ref(null)
const activeRole = ref(ROLES.RESIDENT)
const form = ref({ email: 'resident@habitia.test', password: 'Habitia@123' })
const touched = ref({ email: false, password: false })
const loginError = ref('')

const demoCredentials = {
  [ROLES.RESIDENT]: { email: 'resident@habitia.test', password: 'Habitia@123' },
  [ROLES.SECRETARY]: { email: 'secretary@habitia.test', password: 'Habitia@123' },
  [ROLES.TREASURER]: { email: 'treasurer@habitia.test', password: 'Habitia@123' },
  [ROLES.SECURITY]: { email: 'security@habitia.test', password: 'Habitia@123' },
  [ROLES.COMMITTEE]: { email: 'committee@habitia.test', password: 'Habitia@123' },
}

const roleStories = {
  [ROLES.RESIDENT]: {
    action: 'Open resident workspace',
    promise: 'Pay dues, track complaints, pre-approve visitors, vote, and read society updates from one place.',
    cues: ['Bills', 'Complaints', 'Visitors'],
    snapshot: ['Maintenance due: Rs 4,250', 'Visitor passes: 2 active', 'Complaint: Plumbing in progress'],
  },
  [ROLES.SECRETARY]: {
    action: 'Open admin console',
    promise: 'Review open issues, publish notices, track staff work, and prepare committee reports.',
    cues: ['Complaints', 'Staff', 'Reports'],
    snapshot: ['Open complaints: 14', 'Staff attendance: 92%', 'Reports ready: 3 drafts'],
  },
  [ROLES.TREASURER]: {
    action: 'Open finance desk',
    promise: 'Track collections, record expenses, scan receipts, and forecast cash flow with clean summaries.',
    cues: ['Collections', 'Expenses', 'Forecast'],
    snapshot: ['Collected: Rs 8.7L', 'Flagged expenses: 2', 'Forecast: 4 weeks runway'],
  },
  [ROLES.SECURITY]: {
    action: 'Open gate desk',
    promise: 'Verify OTPs, allow visitors, manage courier handoffs, and keep gate activity visible.',
    cues: ['Visitors', 'OTP', 'Courier'],
    snapshot: ['Awaiting OTP: 3', 'Visitors inside: 8', 'Couriers at gate: 5'],
  },
  [ROLES.COMMITTEE]: {
    action: 'Open oversight view',
    promise: 'Review finance health, open polls, work progress, forecasts, and meeting summaries.',
    cues: ['Finance', 'Polls', 'Work'],
    snapshot: ['Open polls: 2', 'Work items: 7 active', 'MoM summary: ready'],
  },
}

const operatingRows = [
  { icon: 'payment', title: 'Maintenance collection', detail: '83% collected this month', tone: 'success' },
  { icon: 'security', title: 'Gate queue', detail: '3 visitors waiting for OTP', tone: 'info' },
  { icon: 'complaint', title: 'Complaint routing', detail: '14 open, 6 assigned today', tone: 'warn' },
]

const trustSignals = [
  { icon: 'shield', label: 'Role-safe views', text: 'Each reviewer sees only relevant workflows.' },
  { icon: 'spark', label: 'AI as helper', text: 'Reports and routing stay explainable.' },
  { icon: 'tasks', label: 'Demo ready', text: 'Mock data covers every major Milestone flow.' },
]

const activeMeta = computed(() => ROLE_META[activeRole.value])
const activeStory = computed(() => roleStories[activeRole.value])
const formErrors = computed(() => ({
  email: touched.value.email && !form.value.email.trim() ? 'Email is required.' : '',
  password: touched.value.password && !form.value.password ? 'Password is required.' : '',
}))
const hasErrors = computed(() => Object.values(formErrors.value).some(Boolean))

function pick(role) {
  activeRole.value = role
  const credential = demoCredentials[role]
  form.value = { ...credential }
  touched.value = { email: false, password: false }
  loginError.value = ''
}

async function submitLogin() {
  touched.value = { email: true, password: true }
  loginError.value = ''
  if (hasErrors.value || auth.loading) return

  try {
    await auth.login(form.value.email.trim(), form.value.password)
    router.push(route.query.redirect || { name: 'dashboard' })
  } catch (error) {
    loginError.value = error.message || 'Login failed. Check the backend and credentials.'
  }
}

function focusRoleFromKeyboard(event, targetIndex) {
  const buttons = Array.from(event.currentTarget.querySelectorAll('button.role'))
  if (!buttons.length) return

  const safeIndex = (targetIndex + buttons.length) % buttons.length
  const nextButton = buttons[safeIndex]
  const nextRole = nextButton.dataset.role

  if (nextRole) activeRole.value = nextRole
  nextButton.focus()
}

function moveRoleFocus(event, direction) {
  const buttons = Array.from(event.currentTarget.querySelectorAll('button.role'))
  const currentIndex = Math.max(buttons.indexOf(document.activeElement), 0)
  focusRoleFromKeyboard(event, currentIndex + direction)
}

onMounted(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

  gsap.from(heroRef.value?.querySelectorAll('[data-enter]') || [], {
    y: 16,
    opacity: 0,
    duration: 0.38,
    ease: 'power2.out',
    stagger: 0.055,
  })

  gsap.from(rolesRef.value?.children || [], {
    y: 10,
    opacity: 0,
    duration: 0.32,
    ease: 'power2.out',
    stagger: 0.04,
    delay: 0.08,
  })
})
</script>

<template>
  <main class="login" aria-labelledby="login-title">
    <section class="login-hero" ref="heroRef">
      <div class="brand-mark" data-enter>
        <span class="brand-icon"><IconSymbol name="building" :size="23" /></span>
        <span>Habitia</span>
      </div>

      <div class="hero-copy" data-enter>
        <span class="demo-pill">
          <IconSymbol name="spark" :size="15" />
          <ShinyText
            text="Backend connected demo"
            color="oklch(0.93 0.055 78)"
            shine-color="#ffffff"
            :speed="3.1"
            :delay="0.4"
            :spread="115"
            pause-on-hover
          />
        </span>
        <SplitText
          id="login-title"
          tag="h1"
          class="login-title"
          text="Society workspaces, opened by role."
          :delay="16"
          :duration="0.5"
          ease="power3.out"
          split-type="chars"
          root-margin="0px"
        />
        <BlurText
          as="p"
          class="hero-subcopy"
          text="Use seeded reviewer credentials to enter the backend-connected Habitia workspace for payments, gate access, complaints, community updates, operations, and AI reports."
          :delay="48"
          :step-duration="0.34"
          direction="bottom"
        />
      </div>

      <div class="ops-board" data-enter aria-label="Live demo coverage snapshot">
        <div class="ops-head">
          <span>CosTan Heights</span>
          <strong>Today</strong>
        </div>
        <div class="ops-list">
          <article v-for="row in operatingRows" :key="row.title" class="ops-row" :class="`tone-${row.tone}`">
            <span class="ops-icon"><IconSymbol :name="row.icon" :size="18" /></span>
            <span>
              <strong>{{ row.title }}</strong>
              <small>{{ row.detail }}</small>
            </span>
          </article>
        </div>
      </div>

      <div class="trust-list" data-enter aria-label="Demo principles">
        <article v-for="signal in trustSignals" :key="signal.label" class="trust-item">
          <IconSymbol :name="signal.icon" :size="17" />
          <span>
            <strong>{{ signal.label }}</strong>
            <small>{{ signal.text }}</small>
          </span>
        </article>
      </div>
    </section>

    <section class="login-panel" aria-labelledby="role-title" aria-describedby="role-help">
      <div class="panel-head">
        <span class="panel-chip">
          <ShinyText
            text="Real backend login"
            color="var(--c-primary)"
            shine-color="#0ea5a4"
            :speed="3.4"
            :delay="0.2"
            pause-on-hover
          />
        </span>
        <h2 id="role-title">Sign in to Habitia</h2>
        <p id="role-help">
          Select a seeded reviewer account or enter credentials directly. Every login
          calls the Flask API and stores a JWT session.
        </p>
      </div>

      <div class="selected-role" aria-live="polite">
        <div class="selected-icon">
          <IconSymbol :name="activeMeta.icon" :size="24" />
        </div>
        <div>
          <strong>{{ activeMeta.label }}</strong>
          <p>{{ activeStory.promise }}</p>
          <div class="cue-row" aria-label="Role highlights">
            <span v-for="cue in activeStory.cues" :key="cue">{{ cue }}</span>
          </div>
        </div>
      </div>

      <form class="login-form" @submit.prevent="submitLogin">
        <label class="field" for="login-email">
          <span>Email</span>
          <input
            id="login-email"
            class="input"
            v-model="form.email"
            type="email"
            autocomplete="username"
            :aria-invalid="!!formErrors.email"
            @blur="touched.email = true"
          />
          <small v-if="formErrors.email" class="field-error">{{ formErrors.email }}</small>
        </label>

        <label class="field" for="login-password">
          <span>Password</span>
          <input
            id="login-password"
            class="input"
            v-model="form.password"
            type="password"
            autocomplete="current-password"
            :aria-invalid="!!formErrors.password"
            @blur="touched.password = true"
          />
          <small v-if="formErrors.password" class="field-error">{{ formErrors.password }}</small>
        </label>

        <div v-if="loginError" class="form-alert" role="alert">
          <IconSymbol name="error" :size="17" />
          {{ loginError }}
        </div>

        <button class="btn btn-primary btn-block" type="submit" :disabled="auth.loading">
          <IconSymbol :name="auth.loading ? 'ellipsis' : 'logIn'" :size="17" />
          {{ auth.loading ? 'Signing in...' : `Sign in as ${activeMeta.label}` }}
        </button>
      </form>

      <p id="role-keyboard-help" class="sr-only">
        Use arrow keys to move between demo account cards, then press Enter to fill the login form.
      </p>

      <div
        class="roles"
        ref="rolesRef"
        aria-label="Seeded demo accounts"
        aria-describedby="role-keyboard-help"
        @keydown.down.prevent="moveRoleFocus($event, 1)"
        @keydown.right.prevent="moveRoleFocus($event, 1)"
        @keydown.up.prevent="moveRoleFocus($event, -1)"
        @keydown.left.prevent="moveRoleFocus($event, -1)"
        @keydown.home.prevent="focusRoleFromKeyboard($event, 0)"
        @keydown.end.prevent="focusRoleFromKeyboard($event, roles.length - 1)"
      >
        <GlareHover
          v-for="r in roles"
          :key="r"
          as="button"
          type="button"
          class="role"
          width="100%"
          height="auto"
          background="#ffffff"
          border-radius="14px"
          border-color="var(--c-border)"
          glare-color="#ffffff"
          :glare-opacity="0.72"
          :glare-size="320"
          :transition-duration="760"
          :class="{ active: activeRole === r }"
          :data-role="r"
          :aria-describedby="`role-desc-${r}`"
          @click="pick(r)"
          @mouseenter="activeRole = r"
          @focus="activeRole = r"
        >
          <span class="role-ico"><IconSymbol :name="ROLE_META[r].icon" :size="22" /></span>
          <span class="role-copy">
            <span class="role-label">{{ ROLE_META[r].label }}</span>
            <span :id="`role-desc-${r}`" class="role-desc">{{ ROLE_META[r].desc }}</span>
          </span>
          <span class="role-action">Use credentials</span>
          <IconSymbol class="role-chevron" name="chevron" :size="18" />
        </GlareHover>
      </div>

      <div class="role-snapshot" aria-label="Selected role demo data">
        <span v-for="item in activeStory.snapshot" :key="item">{{ item }}</span>
      </div>

      <p class="note">
        Seeded accounts use password <strong>Habitia@123</strong>. Start the backend before signing in.
      </p>
    </section>
  </main>
</template>

<style scoped>
.login {
  min-height: 100vh;
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
  align-items: stretch;
  padding: 16px;
  background:
    linear-gradient(140deg, color-mix(in oklch, var(--c-primary-soft), white 28%), var(--c-bg) 46%, color-mix(in oklch, var(--c-info-soft), white 34%));
}

.login-hero {
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  gap: 22px;
  justify-content: space-between;
  border-radius: var(--radius-lg);
  padding: 24px;
  min-height: 430px;
  color: white;
  background:
    linear-gradient(145deg, oklch(0.23 0.055 202), oklch(0.18 0.035 255) 58%, oklch(0.28 0.08 188));
  box-shadow: 0 14px 30px rgba(16, 34, 42, 0.16);
}

.login-hero::before {
  content: '';
  position: absolute;
  inset: auto 0 0;
  height: 42%;
  background: linear-gradient(0deg, rgba(255,255,255,0.08), transparent);
  pointer-events: none;
}

.brand-mark,
.hero-copy,
.ops-board,
.trust-list {
  position: relative;
  z-index: 1;
}

.brand-mark {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  width: fit-content;
  font-size: 1.02rem;
  font-weight: 800;
}

.brand-icon {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: var(--radius-sm);
  color: var(--c-accent);
  background: rgba(255,255,255,0.1);
}

.hero-copy {
  display: grid;
  gap: 14px;
  max-width: 680px;
}

.demo-pill,
.panel-chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  width: fit-content;
  border-radius: var(--radius-pill);
  font-size: 0.78rem;
  font-weight: 800;
}

.demo-pill {
  padding: 7px 10px;
  color: oklch(0.93 0.055 78);
  background: rgba(255,255,255,0.1);
}

.login-title {
  display: block;
  max-width: 760px;
  font-size: 2.6rem;
  line-height: 1.02;
  letter-spacing: 0;
}

.hero-subcopy {
  max-width: 620px;
  margin: 0;
  color: rgba(255,255,255,0.84);
  font-size: 1rem;
}

.ops-board {
  width: min(100%, 540px);
  border-radius: var(--radius-lg);
  padding: 14px;
  background: rgba(255,255,255,0.1);
}

.ops-head,
.ops-row,
.trust-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.ops-head {
  justify-content: space-between;
  margin-bottom: 10px;
  color: rgba(255,255,255,0.74);
  font-size: 0.84rem;
  font-weight: 700;
}

.ops-head strong {
  color: white;
}

.ops-list {
  display: grid;
  gap: 8px;
}

.ops-row {
  min-height: 58px;
  border-radius: var(--radius-sm);
  padding: 10px;
  background: rgba(255,255,255,0.1);
}

.ops-icon {
  display: grid;
  place-items: center;
  flex: none;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-sm);
  color: white;
}

.tone-success .ops-icon { background: color-mix(in oklch, var(--c-success), transparent 12%); }
.tone-info .ops-icon { background: color-mix(in oklch, var(--c-info), transparent 10%); }
.tone-warn .ops-icon { background: color-mix(in oklch, var(--c-warn), transparent 8%); }

.ops-row strong,
.trust-item strong {
  display: block;
  color: white;
  font-size: 0.9rem;
}

.ops-row small,
.trust-item small {
  display: block;
  color: rgba(255,255,255,0.72);
  font-size: 0.78rem;
  margin-top: 1px;
}

.trust-list {
  display: grid;
  gap: 10px;
}

.trust-item {
  align-items: flex-start;
  color: var(--c-accent);
}

.login-panel {
  display: flex;
  flex-direction: column;
  align-self: center;
  gap: 14px;
  width: 100%;
  max-width: 520px;
  margin: 0 auto;
  border: 1px solid var(--c-border);
  border-radius: var(--radius-lg);
  padding: 18px;
  background: var(--c-surface);
  box-shadow: 0 6px 14px rgba(20, 24, 50, 0.08);
}

.panel-head {
  display: grid;
  gap: 6px;
}

.panel-chip {
  padding: 6px 10px;
  color: var(--c-primary);
  background: var(--c-primary-soft);
}

.panel-head h2 {
  font-size: 1.35rem;
}

.panel-head p {
  margin: 0;
  color: var(--c-text-soft);
  font-size: 0.92rem;
}

.selected-role {
  display: grid;
  grid-template-columns: 46px minmax(0, 1fr);
  gap: 12px;
  align-items: start;
  padding: 12px;
  border-radius: var(--radius);
  background: var(--c-surface-muted);
}

.login-form {
  display: grid;
  gap: 10px;
}

.login-form .field {
  margin-bottom: 0;
}

.form-alert {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  border-radius: var(--radius-sm);
  padding: 10px 12px;
  background: var(--c-danger-soft);
  color: var(--c-danger);
  font-size: 0.86rem;
  font-weight: 700;
}

.selected-icon {
  display: grid;
  place-items: center;
  width: 46px;
  height: 46px;
  border-radius: var(--radius-sm);
  color: var(--c-primary);
  background: color-mix(in oklch, var(--c-primary-soft), white 28%);
}

.selected-role strong {
  display: block;
  font-size: 0.98rem;
}

.selected-role p {
  margin: 3px 0 0;
  color: var(--c-text-soft);
  font-size: 0.86rem;
}

.cue-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 10px;
}

.cue-row span {
  border-radius: var(--radius-pill);
  padding: 4px 8px;
  color: var(--c-primary);
  background: var(--c-primary-soft);
  font-size: 0.72rem;
  font-weight: 800;
}

.roles {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.role {
  display: grid;
  grid-template-columns: 44px minmax(0, 1fr) auto 18px;
  align-items: center;
  gap: 12px;
  min-height: 70px;
  padding: 11px 12px;
  border: 1px solid var(--c-border);
  border-radius: var(--radius);
  background: var(--c-surface);
  color: var(--c-text);
  text-align: left;
  transition: transform .12s ease, border-color .18s ease, background .18s ease;
}

.role:hover,
.role.active {
  border-color: color-mix(in oklch, var(--c-primary), white 28%);
  background: var(--c-primary-soft);
}

.role:focus-visible {
  border-color: var(--c-primary);
  box-shadow: 0 0 0 3px color-mix(in oklch, var(--c-ring), transparent 72%);
}

.role:focus-visible .role-ico {
  color: white;
  background: var(--c-primary);
}

.role:active {
  transform: translateY(1px) scale(0.99);
}

.role-ico {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border-radius: var(--radius-sm);
  color: var(--c-primary);
  background: color-mix(in oklch, var(--c-primary-soft), white 34%);
}

.role-copy {
  min-width: 0;
}

.role-label,
.role-desc {
  display: block;
}

.role-label {
  font-weight: 800;
}

.role-desc {
  margin-top: 2px;
  color: var(--c-text-soft);
  font-size: 0.8rem;
}

.role-action {
  color: var(--c-primary);
  font-size: 0.76rem;
  font-weight: 800;
  white-space: nowrap;
}

.role-chevron {
  color: var(--c-primary);
}

.role-snapshot {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.role-snapshot span {
  border-radius: var(--radius-pill);
  padding: 6px 10px;
  color: var(--c-text-soft);
  background: var(--c-surface-muted);
  font-size: 0.78rem;
  font-weight: 700;
}

.note {
  margin: 0;
  color: var(--c-text-faint);
  text-align: center;
  font-size: 0.78rem;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

@media (max-width: 640px) {
  .login {
    padding: 12px;
  }

  .login-hero {
    min-height: auto;
    gap: 18px;
    padding: 20px;
  }

  .login-title {
    font-size: 2rem;
  }

  .ops-board,
  .trust-list {
    display: none;
  }

  .login-panel {
    padding: 14px;
  }

  .role {
    grid-template-columns: 44px minmax(0, 1fr) 18px;
  }

  .role-action {
    display: none;
  }
}

@media (min-width: 900px) {
  .login {
    grid-template-columns: minmax(0, 1.08fr) minmax(390px, 0.92fr);
    gap: 22px;
    padding: 28px;
  }

  .login-hero {
    min-height: calc(100vh - 56px);
    padding: 40px;
  }

  .login-title {
    font-size: 4.2rem;
  }

  .trust-list {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (prefers-reduced-motion: reduce) {
  .role,
  .btn {
    transition: none;
  }
}
</style>
