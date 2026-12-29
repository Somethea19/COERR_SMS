<script setup>
// STUDENTS: one list of all students in the chosen building and intake.
import { nextTick, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import FormField from '../components/FormField.vue'
import NoIntake from '../components/NoIntake.vue'
import PageButtons from '../components/PageButtons.vue'
import { money, stages } from '../format'
import { useSchool } from '../stores/school'
import { useEnrollments } from '../useEnrollments'

const school = useSchool()
const route = useRoute()
const filters = reactive({ search: '', kind: '', stage: '' })
watch(() => route.query, ({ kind = '', stage = '' }) => Object.assign(filters, { kind, stage }), { immediate: true })
const list = useEnrollments(() => ({ intake: school.intakeId, building: school.buildingId, ...filters }))

const dialog = ref(null)
const editing = ref(null)
const error = ref('')
async function edit(row) {
  editing.value = { ...row }
  error.value = ''
  await nextTick()
  dialog.value.showModal()
}
async function save() {
  const { id, building, level, test_score } = editing.value
  try {
    await api(`enrollments/${id}`, { method: 'PATCH', body: { building, level, test_score: test_score === '' ? null : test_score } })
    dialog.value.close()
    list.reload()
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <NoIntake v-if="!school.intake" />
  <div v-else class="space-y-4">
    <h1>Students in {{ school.building?.name }}, {{ school.intake.name }}</h1>
    <div class="grid gap-3 sm:grid-cols-3">
      <input v-model="filters.search" type="search" class="field" placeholder="Name, phone or number" aria-label="Search students" />
      <select v-model="filters.kind" class="field" aria-label="Kind of student">
        <option value="">New and old students</option>
        <option value="new">New students</option>
        <option value="old">Old students</option>
      </select>
      <select v-model="filters.stage" class="field" aria-label="Status">
        <option value="">Any status</option>
        <option v-for="(label, key) in stages" :key="key" :value="key">{{ label }}</option>
      </select>
    </div>
    <ErrorNote :message="list.error" />

    <template v-if="list.rows.length">
      <p class="text-quiet">{{ list.count }} {{ list.count === 1 ? 'student' : 'students' }}</p>
      <div class="panel overflow-x-auto">
        <table class="table">
          <thead><tr><th>Number</th><th>Student</th><th>Kind</th><th>Level</th><th>Status</th><th>Paid</th><th></th></tr></thead>
          <tbody>
            <tr v-for="row in list.rows" :key="row.id">
              <td class="tabular-nums">{{ row.student.code }}</td>
              <td><RouterLink :to="{ name: 'student', params: { id: row.student.id } }" class="font-medium underline">{{ row.student.full_name }}</RouterLink><br /><span class="text-quiet">{{ row.student.phone }}</span></td>
              <td>{{ row.kind === 'new' ? 'New' : 'Old' }}</td>
              <td class="whitespace-nowrap">{{ school.levelName(row.level) || '–' }}</td>
              <td :class="row.stage === 'enrolled' && 'font-medium text-board'">{{ stages[row.stage] }}</td>
              <td class="tabular-nums">
                <template v-if="row.payment">{{ money(row.payment.total, school.currency) }}<br /><span class="text-quiet">{{ row.payment.receipt_no }}</span></template>
                <template v-else>–</template>
              </td>
              <td class="text-right"><button class="btn-plain" :aria-label="`Edit ${row.student.full_name}`" @click="edit(row)">Edit</button></td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
    <p v-else-if="!list.loading && !list.error" class="panel p-6 text-quiet">No students match.</p>
    <PageButtons :list="list" />

    <dialog ref="dialog" @close="editing = null">
      <form v-if="editing" class="space-y-4" @submit.prevent="save">
        <h2>{{ editing.student.full_name }}</h2>
        <FormField label="Building" :hint="editing.payment ? 'Cannot change after the fee is paid.' : ''">
          <select v-model="editing.building" class="field" :disabled="!!editing.payment">
            <option v-for="b in school.buildings" :key="b.id" :value="b.id">{{ b.name }}</option>
          </select>
        </FormField>
        <FormField label="Level" :hint="editing.school_class ? 'Changing the level takes the student out of their class.' : ''">
          <select v-model="editing.level" class="field">
            <option v-if="!editing.payment" :value="null">No level yet</option>
            <option v-for="l in school.levels" :key="l.id" :value="l.id">{{ l.name }}</option>
          </select>
        </FormField>
        <FormField v-if="editing.kind === 'new'" label="Test score (optional)">
          <input v-model="editing.test_score" type="number" min="0" max="999" step="0.01" class="field" />
        </FormField>
        <ErrorNote :message="error" />
        <div class="flex gap-3">
          <button type="button" class="btn-plain flex-1" @click="dialog.close()">Cancel</button>
          <button class="btn flex-1">Save</button>
        </div>
      </form>
    </dialog>
  </div>
</template>
