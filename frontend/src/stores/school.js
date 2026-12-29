// SCHOOL STORE: data that many pages share: buildings, levels, fees, teachers, intakes,
// and the building and intake chosen at the top of the page.
// After changing one of these lists, call school.load() so every page gets the new data.

import { defineStore } from 'pinia'
import { api } from '../api'

/** Lists every staff page needs, and the intake being worked on. */
export const useSchool = defineStore('school', {
  state: () => ({ intakes: [], buildings: [], levels: [], fees: [], teachers: [], currency: 'USD', intakeId: null, buildingId: Number(localStorage.getItem('building')) || null, loaded: false }),
  getters: {
    intake: (state) => state.intakes.find((i) => i.id === state.intakeId),
    building: (state) => state.buildings.find((b) => b.id === state.buildingId),
    buildingName: (state) => (id) => state.buildings.find((b) => b.id === id)?.name ?? '',
    levelName: (state) => (id) => state.levels.find((l) => l.id === id)?.name ?? '',
    teacherName: (state) => (id) => state.teachers.find((t) => t.id === id)?.full_name ?? 'No teacher yet',
    fee: (state) => (building, kind) => state.fees.find((f) => f.building === building && f.kind === kind),
  },
  actions: {
    /** Each computer remembers its building, so C1's office stays on C1. */
    chooseBuilding(id) {
      this.buildingId = id
      localStorage.setItem('building', id)
    },
    async load() {
      const [intakes, buildings, levels, fees, teachers, info] = await Promise.all(
        ['intakes', 'buildings', 'levels', 'fees', 'teachers', 'info'].map((path) => api(path)),
      )
      Object.assign(this, { intakes, buildings, levels, fees, teachers, currency: info.currency, loaded: true })
      if (!this.building && buildings.length) this.chooseBuilding(buildings[0].id)
      if (!this.intake) this.intakeId = info.current_intake ?? intakes[0]?.id ?? null
    },
  },
})
