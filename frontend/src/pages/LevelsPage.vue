<script setup>
// LEVELS: a box for each level. Click one to see its students in the chosen building.
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import NoIntake from '../components/NoIntake.vue'
import PageButtons from '../components/PageButtons.vue'
import { classTime, stages } from '../format'
import { useSchool } from '../stores/school'
import { useEnrollments } from '../useEnrollments'

const school = useSchool()
const route = useRoute()
const router = useRouter()
const error = ref('')

// The level is kept in the address, so Back returns to the same list.
const level = computed(() => String(route.query.level ?? ''))
const list = useEnrollments(() => ({
  intake: level.value && school.intakeId, building: school.buildingId, level: level.value,
}))

const counts = ref({})
const classes = ref([])
let latest = 0
watch([() => school.intakeId, () => school.buildingId], async ([intake, building]) => {
  if (!intake) return
  const request = ++latest
  try {
    const [rows, all] = await Promise.all([
      api('enrollments/levels', { query: { intake, building } }), api('classes', { query: { intake } })])
    if (request !== latest) return
    counts.value = Object.fromEntries(rows.map((r) => [r.level ?? 'none', r.count]))
    classes.value = all
    error.value = ''
  } catch (e) {
    if (request === latest) error.value = e.message
  }
}, { immediate: true })

const levels = computed(() => [...school.levels, { id: 'none', name: 'No level yet' }]
  .map((l) => ({ key: String(l.id), name: l.name, count: counts.value[l.id] ?? 0 })))
const chosen = computed(() => levels.value.find((l) => l.key === level.value))
const classOf = (row) => classes.value.find((c) => c.id === row.school_class)
</script>

<template>
  <NoIntake v-if="!school.intake" />
  <div v-else class="space-y-6">
    <div>
      <h1>Levels in {{ school.building?.name }}, {{ school.intake.name }}</h1>
      <p class="text-quiet">Click a level to see its students.</p>
    </div>
    <div class="grid grid-cols-[repeat(auto-fill,minmax(8rem,1fr))] gap-2" role="group" aria-label="Level">
      <button
        v-for="l in levels" :key="l.key" :aria-pressed="level === l.key"
        class="rounded-md border px-3 py-2 text-left"
        :class="level === l.key ? 'border-board bg-board text-white' : l.count ? 'border-line bg-white hover:border-board' : 'border-line text-quiet hover:border-board'"
        @click="router.replace({ query: { level: l.key } })"
      >
        <span class="block font-semibold">{{ l.name }}</span>
        <span class="block text-sm tabular-nums">{{ l.count }} {{ l.count === 1 ? 'student' : 'students' }}</span>
      </button>
    </div>
    <ErrorNote :message="error || list.error" />

    <section v-if="chosen">
      <h2 class="mb-2">{{ chosen.name }}</h2>
      <div v-if="list.rows.length" class="panel overflow-x-auto">
        <table class="table">
          <thead><tr><th>Number</th><th>Student</th><th>Phone</th><th>Kind</th><th>Class</th><th>Status</th></tr></thead>
          <tbody>
            <tr v-for="row in list.rows" :key="row.id">
              <td class="tabular-nums">{{ row.student.code }}</td>
              <td><RouterLink :to="{ name: 'student', params: { id: row.student.id } }" class="font-medium underline">{{ row.student.full_name }}</RouterLink></td>
              <td class="tabular-nums">{{ row.student.phone }}</td>
              <td>{{ row.kind === 'new' ? 'New' : 'Old' }}</td>
              <td class="whitespace-nowrap">{{ classOf(row) ? classTime(classOf(row)) : '–' }}</td>
              <td>{{ stages[row.stage] }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else-if="!list.loading" class="panel p-6 text-quiet">No students here in {{ school.building?.name }}.</p>
      <PageButtons :list="list" />
    </section>
  </div>
</template>
