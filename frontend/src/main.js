import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './assets/styles.css'
import { configureApi } from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import { registerSW } from 'virtual:pwa-register'

const app = createApp(App)
const pinia = createPinia()
app.use(pinia)

const auth = useAuthStore(pinia)
configureApi({
  getToken: () => auth.token,
  onUnauthorized: () => {
    auth.logout()
    router.push({ name: 'login' })
  },
})

app.use(router)
app.mount('#app')

registerSW({ immediate: true })
