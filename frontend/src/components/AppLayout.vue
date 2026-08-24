<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useDataStore } from '@/stores/data'
import { navForRole } from '@/config/roles'
import IconSymbol from '@/components/IconSymbol.vue'

const auth = useAuthStore()
const data = useDataStore()
const route = useRoute()
const router = useRouter()

const drawerOpen = ref(false)
const nav = computed(() => navForRole(auth.role))
const primaryNav = computed(() => nav.value.filter((i) => i.primary).slice(0, 5))

// group items for the sidebar / drawer
const grouped = computed(() => {
  const groups = {}
  nav.value.forEach((i) => {
    const g = i.group || 'Main'
    ;(groups[g] = groups[g] || []).push(i)
  })
  return groups
})

const pageTitle = computed(() => {
  const item = nav.value.find((i) => i.to === route.path)
  return item ? item.label : 'Habitia'
})

// simple notification count for the bell
const notifCount = computed(() => data.visitorsAwaiting.length + data.openComplaints.length)
const initials = computed(() => auth.profile?.name
  ?.split(/\s+/)
  .filter(Boolean)
  .slice(0, 2)
  .map((part) => part[0])
  .join('') || 'H')

function go(to) { router.push(to); drawerOpen.value = false }
function logout() { auth.logout(); router.push({ name: 'login' }) }
</script>

<template>
  <div class="shell">
    <a class="skip-link" href="#main-content">Skip to main content</a>

    <!-- Desktop sidebar -->
    <aside class="sidebar">
      <div class="brand">
        <span class="brand-logo"><IconSymbol name="building" :size="22" /></span>
        <div>
          <div class="brand-name">Habitia</div>
          <div class="brand-sub">{{ data.society.name }}</div>
        </div>
      </div>
      <nav class="side-nav" aria-label="Primary navigation">
        <template v-for="(items, group) in grouped" :key="group">
          <div class="side-group">{{ group }}</div>
          <button
            type="button"
            v-for="item in items" :key="item.key"
            class="side-link" :class="{ active: route.path === item.to }"
            @click="go(item.to)"
          >
            <span class="side-ico"><IconSymbol :name="item.icon" :size="18" /></span>
            {{ item.label }}
          </button>
        </template>
      </nav>
      <div class="side-foot">
        <div class="profile">
          <span class="avatar">{{ initials }}</span>
          <div class="grow">
            <div class="profile-name">{{ auth.profile.name }}</div>
            <div class="profile-role">{{ auth.profile.label }}</div>
          </div>
        </div>
        <button type="button" class="btn btn-ghost btn-block btn-sm mt-8" @click="logout">
          <IconSymbol name="logOut" :size="16" />
          Sign out
        </button>
      </div>
    </aside>

    <!-- Main column -->
    <div class="main">
      <header class="topbar">
        <button type="button" class="icon-btn only-mobile" @click="drawerOpen = true" aria-label="Menu" :aria-expanded="drawerOpen">
          <IconSymbol name="menu" :size="21" />
        </button>
        <div class="topbar-title">{{ pageTitle }}</div>
        <div class="row" style="gap:8px">
          <button type="button" class="icon-btn" @click="go('/announcements')" aria-label="Notifications">
            <IconSymbol name="bell" :size="20" />
            <span v-if="notifCount" class="dot">{{ notifCount }}</span>
          </button>
          <span class="avatar sm only-desktop">{{ initials }}</span>
        </div>
      </header>

      <main id="main-content" class="content" tabindex="-1">
        <div class="container">
          <slot />
        </div>
      </main>

      <!-- Mobile bottom nav -->
      <nav class="bottom-nav" aria-label="Primary mobile navigation">
        <button
          type="button"
          v-for="item in primaryNav" :key="item.key"
          class="bn-item" :class="{ active: route.path === item.to }"
          @click="go(item.to)"
        >
          <span class="bn-ico"><IconSymbol :name="item.icon" :size="20" /></span>
          <span class="bn-label">{{ item.label }}</span>
        </button>
        <button type="button" class="bn-item" :class="{ active: drawerOpen }" @click="drawerOpen = true">
          <span class="bn-ico"><IconSymbol name="ellipsis" :size="20" /></span><span class="bn-label">More</span>
        </button>
      </nav>
    </div>

    <!-- Mobile drawer -->
    <transition name="fade">
      <div v-if="drawerOpen" class="scrim" @click="drawerOpen = false"></div>
    </transition>
    <transition name="slide">
      <aside v-if="drawerOpen" class="drawer" role="dialog" aria-modal="true" aria-label="Navigation menu">
        <div class="brand">
          <span class="brand-logo"><IconSymbol name="building" :size="22" /></span>
          <div><div class="brand-name">Habitia</div><div class="brand-sub">{{ auth.profile.label }}</div></div>
          <button type="button" class="icon-btn grow" style="justify-content:flex-end" @click="drawerOpen = false" aria-label="Close menu">
            <IconSymbol name="close" :size="20" />
          </button>
        </div>
        <nav class="side-nav" aria-label="Full mobile navigation">
          <template v-for="(items, group) in grouped" :key="group">
            <div class="side-group">{{ group }}</div>
            <button
              type="button"
              v-for="item in items" :key="item.key"
              class="side-link" :class="{ active: route.path === item.to }"
              @click="go(item.to)"
            >
              <span class="side-ico"><IconSymbol :name="item.icon" :size="18" /></span>
              {{ item.label }}
            </button>
          </template>
        </nav>
        <button type="button" class="btn btn-ghost btn-block mt-16" @click="logout">
          <IconSymbol name="logOut" :size="16" />
          Sign out
        </button>
      </aside>
    </transition>
  </div>
</template>

<style scoped>
.shell { display: flex; min-height: 100vh; }
.skip-link {
  position: fixed;
  left: 12px;
  top: 12px;
  z-index: 70;
  transform: translateY(-140%);
  padding: 9px 12px;
  border-radius: var(--radius-sm);
  color: #fff;
  background: var(--c-primary);
  font-weight: 800;
  box-shadow: var(--shadow-sm);
  transition: transform .16s ease;
}
.skip-link:focus { transform: translateY(0); }

/* sidebar — hidden on mobile */
.sidebar { display: none; }
.brand { display: flex; align-items: center; gap: 10px; padding: 16px 18px; }
.brand-logo { width: 40px; height: 40px; border-radius: var(--radius-sm); display: grid; place-items: center; color: var(--c-primary); background: var(--c-primary-soft); flex: none; }
.brand-name { font-weight: 800; font-size: 1.1rem; }
.brand-sub { font-size: 0.74rem; color: var(--c-text-faint); }
.side-nav { flex: 1; overflow-y: auto; padding: 4px 10px 10px; }
.side-group { font-size: 0.74rem; color: var(--c-text-faint); font-weight: 700; padding: 14px 10px 4px; }
.side-link { display: flex; align-items: center; gap: 11px; width: 100%; text-align: left; padding: 9px 11px; border: none; background: transparent; border-radius: var(--radius-sm); color: var(--c-text-soft); font-weight: 600; font-size: 0.9rem; }
.side-link:hover { background: var(--c-bg); }
.side-link.active { background: var(--c-primary-soft); color: var(--c-primary); }
.side-ico { width: 22px; display: inline-grid; place-items: center; }
.side-foot { padding: 12px; border-top: 1px solid var(--c-border); }
.profile { display: flex; align-items: center; gap: 10px; }
.profile-name { font-weight: 700; font-size: 0.86rem; }
.profile-role { font-size: 0.74rem; color: var(--c-text-faint); }

.avatar { width: 38px; height: 38px; border-radius: 50%; background: var(--c-primary-soft); color: var(--c-primary); display: grid; place-items: center; font-size: 0.78rem; font-weight: 800; flex: none; }
.avatar.sm { width: 32px; height: 32px; font-size: 0.72rem; }

/* main column */
.main { flex: 1; display: flex; flex-direction: column; min-width: 0; }
.topbar {
  position: sticky; top: 0; z-index: 20; height: var(--header-h);
  display: flex; align-items: center; gap: 12px; padding: 0 14px;
  background: rgba(255,255,255,0.9); backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--c-border);
}
.topbar-title { font-weight: 700; font-size: 1.05rem; flex: 1; }
.icon-btn { background: transparent; border: none; min-width: 44px; min-height: 44px; padding: 8px; border-radius: var(--radius-sm); position: relative; color: var(--c-text); display: inline-flex; align-items: center; justify-content: center; }
.icon-btn:hover { background: var(--c-bg); }
.dot { position: absolute; top: 0; right: 0; background: var(--c-danger); color: #fff; font-size: 0.62rem; font-weight: 700; min-width: 16px; height: 16px; border-radius: var(--radius-pill); display: grid; place-items: center; padding: 0 4px; }

.content { flex: 1; padding-bottom: calc(var(--nav-h) + var(--safe-b) + 8px); }

/* bottom nav — mobile only */
.bottom-nav {
  position: fixed; bottom: 0; left: 0; right: 0; z-index: 30;
  height: calc(var(--nav-h) + var(--safe-b)); padding-bottom: var(--safe-b);
  display: flex; background: var(--c-surface); border-top: 1px solid var(--c-border);
  box-shadow: 0 -2px 12px rgba(20,24,50,0.05);
}
.bn-item { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; background: transparent; border: none; color: var(--c-text-faint); padding: 6px 2px; }
.bn-ico { line-height: 1; display: inline-grid; place-items: center; }
.bn-label { font-size: 0.66rem; font-weight: 600; }
.bn-item.active { color: var(--c-primary); }

/* drawer */
.scrim { position: fixed; inset: 0; background: rgba(15,18,40,0.45); z-index: 40; }
.drawer { position: fixed; top: 0; bottom: 0; left: 0; width: 82%; max-width: 320px; z-index: 50; background: var(--c-surface); display: flex; flex-direction: column; padding: 0 12px 16px; overflow-y: auto; }
.slide-enter-active, .slide-leave-active { transition: transform .22s ease; }
.slide-enter-from, .slide-leave-to { transform: translateX(-100%); }

.only-desktop { display: none; }
.only-mobile { display: inline-flex; }

/* ===== desktop ===== */
@media (min-width: 900px) {
  .sidebar { display: flex; flex-direction: column; width: var(--sidebar-w); border-right: 1px solid var(--c-border); background: var(--c-surface); position: sticky; top: 0; height: 100vh; }
  .bottom-nav { display: none; }
  .content { padding-bottom: 24px; }
  .topbar { height: var(--header-h); }
  .only-mobile { display: none; }
  .only-desktop { display: inline-flex; }
  .drawer, .scrim { display: none; }
}
</style>
