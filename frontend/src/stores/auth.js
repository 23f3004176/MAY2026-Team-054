import { defineStore } from 'pinia'
import { ROLE_META } from '@/config/roles'
import { apiRequest } from '@/services/api'

const STORAGE_KEY = 'habitia.auth.v2'

function readSession() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null')
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => {
    const saved = readSession()
    return {
      token: saved?.token || null,
      user: saved?.user || null,
      bootstrapped: false,
      loading: false,
      error: '',
    }
  },
  getters: {
    role: (s) => s.user?.role || null,
    isAuthenticated: (s) => !!s.token && !!s.user,
    profile: (s) => {
      if (!s.user?.role) return null
      const meta = ROLE_META[s.user.role] || {}
      return { ...meta, ...s.user, label: meta.label || s.user.role }
    },
  },
  actions: {
    persist() {
      if (!this.token || !this.user) {
        localStorage.removeItem(STORAGE_KEY)
        return
      }
      localStorage.setItem(STORAGE_KEY, JSON.stringify({ token: this.token, user: this.user }))
    },
    async initialize() {
      if (this.bootstrapped) return this.isAuthenticated
      this.bootstrapped = true
      if (!this.token) return false

      try {
        await this.refreshProfile()
        return true
      } catch {
        this.logout()
        return false
      }
    },
    async login(email, password) {
      this.loading = true
      this.error = ''
      try {
        const { data } = await apiRequest('/auth/login', {
          method: 'POST',
          body: { email, password },
          auth: false,
        })
        this.token = data.access_token
        this.user = data.user
        this.bootstrapped = true
        this.persist()
        return this.user
      } catch (error) {
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },
    async refreshProfile() {
      const { data } = await apiRequest('/auth/me')
      this.user = data
      this.persist()
      return data
    },
    async updateProfile(payload) {
      const { data } = await apiRequest('/auth/me', { method: 'PATCH', body: payload })
      this.user = data
      this.persist()
      return data
    },
    async changePassword(payload) {
      const { data } = await apiRequest('/auth/change-password', { method: 'POST', body: payload })
      this.user = data
      this.persist()
      return data
    },
    logout() {
      this.token = null
      this.user = null
      this.error = ''
      this.bootstrapped = true
      localStorage.removeItem(STORAGE_KEY)
    },
  },
})
