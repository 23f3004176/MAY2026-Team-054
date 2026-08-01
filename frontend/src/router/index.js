import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  { path: '/', name: 'landing', component: () => import('@/views/LandingView.vue'), meta: { public: true } },
  { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue'), meta: { public: true } },
  { path: '/dashboard', name: 'dashboard', component: () => import('@/views/DashboardView.vue') },

  // Epic 1 — Finance
  { path: '/finance', name: 'finance', component: () => import('@/views/finance/FinanceDashboard.vue') },
  { path: '/expenses', name: 'expenses', component: () => import('@/views/finance/ExpensesView.vue') },
  { path: '/pay', name: 'pay', component: () => import('@/views/finance/PayMaintenanceView.vue') },

  // Epic 2 — Security & Visitors
  { path: '/visitors', name: 'visitors', component: () => import('@/views/security/VisitorsView.vue') },
  { path: '/courier', name: 'courier', component: () => import('@/views/security/CourierView.vue') },
  { path: '/preapprove', name: 'preapprove', component: () => import('@/views/security/PreApproveView.vue') },

  // Epic 3 — Complaints
  { path: '/complaints', name: 'complaints', component: () => import('@/views/complaints/ComplaintsView.vue') },

  // Epic 4 — Community
  { path: '/announcements', name: 'announcements', component: () => import('@/views/community/AnnouncementsView.vue') },
  { path: '/documents', name: 'documents', component: () => import('@/views/community/DocumentsView.vue') },
  { path: '/polls', name: 'polls', component: () => import('@/views/community/PollsView.vue') },

  // Epic 5 — Operations
  { path: '/staff', name: 'staff', component: () => import('@/views/operations/StaffView.vue') },
  { path: '/utility', name: 'utility', component: () => import('@/views/operations/UtilityView.vue') },
  { path: '/work', name: 'work', component: () => import('@/views/operations/WorkProgressView.vue') },
  { path: '/society-setup', name: 'society-setup', component: () => import('@/views/operations/SocietySetupView.vue') },

  // Epic 6 — AI
  { path: '/ai/chatbot', name: 'chatbot', component: () => import('@/views/ai/ChatbotView.vue') },
  { path: '/ai/receipt', name: 'receipt', component: () => import('@/views/ai/ReceiptScannerView.vue') },
  { path: '/ai/forecast', name: 'forecast', component: () => import('@/views/ai/ForecastView.vue') },
  { path: '/ai/reports', name: 'reports', component: () => import('@/views/ai/ReportsView.vue') },

  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  await auth.initialize()
  if (!to.meta.public && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.name === 'login' && auth.isAuthenticated) return { name: 'dashboard' }
  return true
})

export default router
