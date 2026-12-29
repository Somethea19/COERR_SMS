import { createPinia } from 'pinia'
import { createApp } from 'vue'
import { whenLoggedOut } from './api'
import App from './App.vue'
import router from './router'
import { useSchool } from './stores/school'
import { useSession } from './stores/session'
import './style.css'

createApp(App).use(createPinia()).use(router).mount('#app')

whenLoggedOut(() => {
  useSession().user = null
  useSchool().$reset()
  router.push({ name: 'login', query: { next: router.currentRoute.value.fullPath } })
})
