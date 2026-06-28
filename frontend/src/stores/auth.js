import { defineStore } from 'pinia'
import { ROLE_META } from '@/config/roles'

const STORAGE_KEY = 'habitia.auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    role: JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null'),
  }),
  getters: {
    isAuthenticated: (s) => !!s.role,
    profile: (s) => (s.role ? { role: s.role, ...ROLE_META[s.role] } : null),
  },
  actions: {
    login(role) {
      this.role = role
      localStorage.setItem(STORAGE_KEY, JSON.stringify(role))
    },
    logout() {
      this.role = null
      localStorage.removeItem(STORAGE_KEY)
    },
  },
})
