<script setup>
// TEST RESULTS: new students waiting for a level. Saving a level moves them to Payments.
import { reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import NoIntake from '../components/NoIntake.vue'
import PageButtons from '../components/PageButtons.vue'
import { day } from '../format'
import { useSchool } from '../stores/school'
import { useEnrollments } from '../useEnrollments'

const school = useSchool()
const search = ref(String(useRoute().query.search ?? ''))
const list = useEnrollments(() => ({ intake: school.intakeId, building: school.buildingId, stage: 'waiting_test', search: search.value }))
// What staff typed but have not saved yet, for each student.
const drafts = reactive({})
const saved = ref('')
const error = ref('')
const savingId = ref(null)

const draft = (id) => (drafts[id] ??= { test_score: '', level: '' })

async function save(row) {
  const { test_score, level } = draft(row.id)
  savingId.value = row.id
  error.value = saved.value = ''
  try {
    await api(`enrollments/${row.id}`, { method: 'PATCH', body: { level, test_score: test_score === '' ? null : test_score } })
    delete drafts[row.id]
    saved.value = `${row.student.full_name} is in ${school.levelName(level)}.`
    await list.reload()
  } catch (e) {
    error.value = `${row.student.full_name}: ${e.message}`
  }
  savingId.value = null
}
</script>

<template>
  <NoIntake v-if="!school.intake" />
  <div v-else class="space-y-4">
    <div>
      <h1>Test results in {{ school.building?.name }}</h1>
      <p class="text-quiet">New students waiting for a level. Test date: {{ day(school.intake.test_date) }}</p>
    </div>
    <p v-if="!school.levels.length" class="rounded-md bg-chalk/25 px-4 py-3">
      There are no levels to choose from. Add them in <RouterLink :to="{ name: 'setup' }" class="font-semibold underline">Setup</RouterLink>.
    </p>
    <input v-model="search" type="search" class="field max-w-sm" placeholder="Name, phone or student number" aria-label="Search students" />
    <p v-if="saved" role="status" class="rounded-md bg-board-soft px-3 py-2 text-board">{{ saved }}</p>
    <ErrorNote :message="error || list.error" />

    <div v-if="list.rows.length" class="panel overflow-x-auto">
      <table class="table">
        <thead><tr><th>Number</th><th>Student</th><th>Score (optional)</th><th>Level</th><th></th></tr></thead>
        <tbody>
          <tr v-for="row in list.rows" :key="row.id">
            <td class="tabular-nums">{{ row.student.code }}</td>
            <td><span class="font-medium">{{ row.student.full_name }}</span><br /><span class="text-quiet">{{ row.student.phone }}</span></td>
            <td><input v-model="draft(row.id).test_score" type="number" min="0" max="999" step="0.01" class="field !w-24" :aria-label="`Score for ${row.student.full_name}`" /></td>
            <td>
              <select v-model="draft(row.id).level" class="field min-w-32" :aria-label="`Level for ${row.student.full_name}`">
                <option value="" disabled>Choose</option>
                <option v-for="l in school.levels" :key="l.id" :value="l.id">{{ l.name }}</option>
              </select>
            </td>
            <td class="text-right"><button class="btn" :disabled="!draft(row.id).level || savingId === row.id" @click="save(row)">Save</button></td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else-if="!list.loading && !list.error" class="panel p-6 text-quiet">
      {{ search ? 'No waiting student matches this search.' : 'No students are waiting for a test result.' }}
    </p>
    <PageButtons :list="list" />
  </div>
</template>
