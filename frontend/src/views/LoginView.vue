<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { gsap } from 'gsap'
import { useAuthStore } from '@/stores/auth'
import { ROLES, ROLE_META } from '@/config/roles'
import IconSymbol from '@/components/IconSymbol.vue'

const router = useRouter()
const auth = useAuthStore()
const roles = Object.values(ROLES)
const heroRef = ref(null)
const rolesRef = ref(null)
const activeRole = ref(ROLES.RESIDENT)

const societySignals = [
  'Maintenance',
  'Gate access',
  'Complaints',
  'Finance',
  'Polls',
  'AI reports',
]

function pick(role) {
  auth.login(role)
  router.push({ name: 'dashboard' })
}

onMounted(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  gsap.from(heroRef.value?.children || [], {
    y: 16,
    opacity: 0,
    duration: 0.42,
    ease: 'power2.out',
    stagger: 0.06,
  })
  gsap.from(rolesRef.value?.children || [], {
    y: 12,
    opacity: 0,
    duration: 0.36,
    ease: 'power2.out',
    stagger: 0.045,
    delay: 0.14,
  })
})
</script>

<template>
  <div class="login">
    <section class="login-hero" ref="heroRef" aria-labelledby="login-title">
      <div class="brand-mark">
        <IconSymbol name="building" :size="24" />
        <span>Habitia</span>
      </div>

      <h1 id="login-title">
        Run your society
        <span class="inline-image" aria-hidden="true"></span>
        without the daily back-and-forth.
      </h1>

      <p class="hero-copy">
        A role-aware workspace for payments, gate entry, complaints, staff work,
        announcements, and AI-assisted reports.
      </p>

      <div class="hero-actions" aria-label="Featured entry points">
        <button class="btn btn-primary" @click="pick(ROLES.RESIDENT)">
          <IconSymbol name="resident" :size="18" />
          Start as resident
        </button>
        <button class="btn btn-ghost" @click="pick(ROLES.SECRETARY)">
          <IconSymbol name="secretary" :size="18" />
          Open admin view
        </button>
      </div>

      <div class="signal-marquee" aria-hidden="true">
        <div class="signal-track">
          <span v-for="item in [...societySignals, ...societySignals]" :key="item">{{ item }}</span>
        </div>
      </div>
    </section>

    <section class="login-panel" aria-label="Choose a role">
      <div class="panel-head">
        <p>Choose your workspace</p>
        <span>{{ ROLE_META[activeRole].flat }}</span>
      </div>

      <div class="roles" ref="rolesRef">
        <button
          v-for="r in roles"
          :key="r"
          class="role"
          :class="{ active: activeRole === r }"
          @click="pick(r)"
          @mouseenter="activeRole = r"
          @focus="activeRole = r"
        >
          <span class="role-ico"><IconSymbol :name="ROLE_META[r].icon" :size="22" /></span>
          <span class="grow">
            <span class="role-label">{{ ROLE_META[r].label }}</span>
            <span class="role-desc">{{ ROLE_META[r].desc }}</span>
          </span>
          <IconSymbol name="chevron" :size="18" />
        </button>
      </div>

      <div class="preview-card">
        <div class="preview-icon"><IconSymbol :name="ROLE_META[activeRole].icon" :size="24" /></div>
        <div>
          <strong>{{ ROLE_META[activeRole].name }}</strong>
          <p>{{ ROLE_META[activeRole].label }} · {{ ROLE_META[activeRole].flat }}</p>
        </div>
      </div>

      <p class="note">Demo build. Pick any role to explore the Milestone-2 frontend.</p>
    </section>
  </div>
</template>

<style scoped>
.login {
  min-height: 100vh;
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
  align-items: stretch;
  padding: 18px;
  background:
    radial-gradient(circle at 14% 10%, color-mix(in oklch, var(--c-primary-soft), white 18%) 0, transparent 34%),
    linear-gradient(135deg, oklch(0.97 0.012 250), oklch(0.925 0.026 205));
}

.login-hero {
  position: relative;
  overflow: hidden;
  min-height: 52vh;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  gap: 20px;
  border-radius: 18px;
  padding: clamp(24px, 5vw, 56px);
  color: #fff;
  background:
    linear-gradient(90deg, rgba(10, 30, 34, 0.9), rgba(10, 30, 34, 0.42)),
    url('https://picsum.photos/seed/habitia-courtyard/1400/1000') center / cover;
}

.login-hero::after {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at 70% 20%, rgba(255,255,255,0.22), transparent 28%);
  pointer-events: none;
}

.brand-mark {
  position: relative;
  z-index: 1;
  display: inline-flex;
  align-items: center;
  gap: 10px;
  width: fit-content;
  font-weight: 800;
}

.brand-mark svg { color: var(--c-accent); }

h1 {
  position: relative;
  z-index: 1;
  max-width: 860px;
  font-size: clamp(2.35rem, 6vw, 4.9rem);
  line-height: 0.98;
  letter-spacing: -0.03em;
}

.inline-image {
  display: inline-block;
  width: clamp(74px, 12vw, 140px);
  height: clamp(34px, 5.5vw, 56px);
  margin: 0 8px;
  border-radius: 999px;
  vertical-align: middle;
  background: url('https://picsum.photos/seed/habitia-garden/420/180') center / cover;
  box-shadow: inset 0 0 0 1px rgba(255,255,255,0.35);
}

.hero-copy {
  position: relative;
  z-index: 1;
  max-width: 620px;
  margin: 0;
  color: rgba(255,255,255,0.86);
  font-size: 1rem;
}

.hero-actions {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.hero-actions .btn-ghost {
  border-color: rgba(255,255,255,0.32);
  color: #fff;
  background: rgba(255,255,255,0.08);
}

.hero-actions .btn-ghost:hover { background: rgba(255,255,255,0.16); color: #fff; }

.signal-marquee {
  position: relative;
  z-index: 1;
  width: min(100%, 620px);
  overflow: hidden;
  color: rgba(255,255,255,0.72);
  mask-image: linear-gradient(90deg, transparent, black 16%, black 84%, transparent);
}

.signal-track {
  display: flex;
  gap: 28px;
  width: max-content;
  animation: marquee 18s linear infinite;
}

.signal-track span {
  font-size: 0.82rem;
  font-weight: 700;
  white-space: nowrap;
}

.login-panel {
  display: flex;
  flex-direction: column;
  align-self: center;
  gap: 14px;
  width: 100%;
  max-width: 456px;
  margin: 0 auto;
  background: var(--c-surface);
  border: 1px solid var(--c-border);
  border-radius: 18px;
  padding: 18px;
  box-shadow: var(--shadow);
}

.panel-head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }
.panel-head p { margin: 0; font-weight: 800; }
.panel-head span { color: var(--c-text-soft); font-size: 0.82rem; font-weight: 700; }

.roles { display: flex; flex-direction: column; gap: 10px; }
.role {
  display: grid;
  grid-template-columns: 44px minmax(0, 1fr) auto;
  align-items: center;
  gap: 12px;
  min-height: 68px;
  padding: 11px 12px;
  border: 1px solid var(--c-border);
  border-radius: 14px;
  background: #fff;
  color: var(--c-text);
  text-align: left;
  transition: border .18s ease, background .18s ease, transform .12s ease;
}
.role:hover, .role.active { border-color: color-mix(in oklch, var(--c-primary), white 30%); background: var(--c-primary-soft); }
.role:active { transform: scale(0.99); }
.role-ico { width: 44px; height: 44px; display: grid; place-items: center; border-radius: 12px; color: var(--c-primary); background: color-mix(in oklch, var(--c-primary-soft), white 34%); }
.role-label { display: block; font-weight: 800; }
.role-desc { display: block; font-size: 0.8rem; color: var(--c-text-soft); margin-top: 2px; }

.preview-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 14px;
  background: var(--c-surface-muted);
}
.preview-card p { margin: 2px 0 0; color: var(--c-text-soft); font-size: 0.82rem; }
.preview-icon { width: 44px; height: 44px; display: grid; place-items: center; border-radius: 12px; color: var(--c-warn); background: var(--c-accent-soft); }
.note { text-align: center; font-size: 0.78rem; color: var(--c-text-faint); margin: 0; }

@keyframes marquee {
  from { transform: translateX(0); }
  to { transform: translateX(-50%); }
}

@media (min-width: 900px) {
  .login {
    grid-template-columns: minmax(0, 1.18fr) minmax(360px, 0.82fr);
    padding: 28px;
  }
  .login-hero { min-height: calc(100vh - 56px); }
}

@media (prefers-reduced-motion: reduce) {
  .signal-track { animation: none; }
}
</style>
