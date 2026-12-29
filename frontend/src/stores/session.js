// SESSION STORE: who is logged in. user.is_boss is true for the boss and admin.

import { defineStore } from 'pinia'
import { api } from '../api'

export const useSession = defineStore('session', {
  state: () => ({ user: null, checked: false }),
  actions: {
    async check() {
      this.user = (await api('auth/me')).user
      this.checked = true
    },
    async login(username, password) {
      this.user = (await api('auth/login', { method: 'POST', body: { username, password } })).user
    },
    async logout() {
      await api('auth/logout', { method: 'POST' })
      this.user = null
    },
  },
})
