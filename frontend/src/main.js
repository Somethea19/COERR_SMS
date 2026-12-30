// START: the website begins here. You rarely need to change this file.

import { createPinia } from 'pinia'
import { createApp } from 'vue'
import { whenLoggedOut } from './api'
import App from './App.vue'
import router from './router'
import { useSchool } from './stores/school'
import { useSession } from './stores/session'
import './style.css'

createApp(App).use(createPinia()).use(router).mount('#app')

// When the login ends, clear the data and go back to the login page.
whenLoggedOut(() => {
  // Many requests can fail together. Only the first one opens the login page.
  if (!useSession().user) return
  useSession().user = null
  useSchool().$reset()
  router.push({ name: 'login', query: { next: router.currentRoute.value.fullPath } })
})
