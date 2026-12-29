// A list of students that loads itself again when a filter changes (building, level, search...).
// Used by Students, Levels, Test results, Payments and Classes. It shows 50 students on each page
// (PAGE_SIZE in backend/config/settings.py).

import { reactive, watch } from 'vue'
import { api } from './api'

/** A page of enrollments that reloads when its filters change. */
export function useEnrollments(filters) {
  let latest = 0
  let timer
  const list = reactive({
    rows: [], count: 0, page: 1, next: null, loading: true, error: '',
    async go(page) {
      const request = ++latest
      list.loading = true
      try {
        const data = await api('enrollments', { query: { ...filters(), page } })
        if (request !== latest) return // a newer search has replaced this one
        Object.assign(list, { rows: data.results, count: data.count, next: data.next, page, error: '' })
      } catch (e) {
        if (request !== latest) return
        if (e.status === 404 && page > 1) return list.go(1)
        list.error = e.message
      }
      list.loading = false
    },
    reload: () => list.go(list.page),
  })
  watch(filters, (now, before) => {
    if (!now.intake || JSON.stringify(now) === JSON.stringify(before)) return
    clearTimeout(timer)
    timer = setTimeout(() => list.go(1), before && now.search !== before.search ? 250 : 0)
  }, { immediate: true })
  return list
}
