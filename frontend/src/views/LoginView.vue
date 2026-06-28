<script setup>
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ROLES, ROLE_META } from '@/config/roles'

const router = useRouter()
const auth = useAuthStore()
const roles = Object.values(ROLES)

function pick(role) {
  auth.login(role)
  router.push({ name: 'dashboard' })
}
</script>

<template>
  <div class="login">
    <div class="login-card">
      <div class="hero">
        <div class="logo">🏠</div>
        <h1>Habitia</h1>
        <p>AI-Powered Residential Society Management</p>
      </div>

      <p class="prompt">Sign in as</p>
      <div class="roles">
        <button v-for="r in roles" :key="r" class="role" @click="pick(r)">
          <span class="role-ico">{{ ROLE_META[r].icon }}</span>
          <span class="grow">
            <span class="role-label">{{ ROLE_META[r].label }}</span>
            <span class="role-desc">{{ ROLE_META[r].desc }}</span>
          </span>
          <span class="chev">→</span>
        </button>
      </div>
      <p class="note">Demo build — pick any role to explore. No password required.</p>
    </div>
  </div>
</template>

<style scoped>
.login { min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 20px;
  background: linear-gradient(160deg, #4f46e5 0%, #6366f1 40%, #0ea5e9 100%); }
.login-card { width: 100%; max-width: 440px; background: #fff; border-radius: 22px; padding: 26px 22px; box-shadow: var(--shadow-lg); }
.hero { text-align: center; margin-bottom: 22px; }
.logo { font-size: 2.6rem; }
.hero h1 { font-size: 1.8rem; font-weight: 800; margin-top: 4px; }
.hero p { color: var(--c-text-soft); font-size: 0.88rem; margin-top: 4px; }
.prompt { font-weight: 700; font-size: 0.82rem; text-transform: uppercase; letter-spacing: .05em; color: var(--c-text-faint); margin: 0 0 10px; }
.roles { display: flex; flex-direction: column; gap: 10px; }
.role { display: flex; align-items: center; gap: 13px; padding: 13px 14px; border: 1px solid var(--c-border); border-radius: 14px; background: #fff; text-align: left; transition: border .15s, transform .05s; }
.role:hover { border-color: var(--c-primary); background: var(--c-primary-soft); }
.role:active { transform: scale(0.99); }
.role-ico { font-size: 1.5rem; width: 30px; text-align: center; }
.role-label { display: block; font-weight: 700; }
.role-desc { display: block; font-size: 0.78rem; color: var(--c-text-soft); }
.chev { color: var(--c-text-faint); font-size: 1.1rem; }
.note { text-align: center; font-size: 0.76rem; color: var(--c-text-faint); margin-top: 18px; }
</style>
