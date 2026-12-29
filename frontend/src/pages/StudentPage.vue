<script setup>
// ONE STUDENT: details, class, and history of every intake.
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import FormField from '../components/FormField.vue'
import StudentFields from '../components/StudentFields.vue'
import { classTime, day, money, nextStep, stages } from '../format'
import { useSchool } from '../stores/school'

const school = useSchool()
const route = useRoute()
const student = ref(null)
const form = ref(null)
const fields = ref({})
const error = ref('')
const intakeName = (id) => school.intakes.find((i) => i.id === id)?.name

// The class can be chosen once the student has paid in this intake.
const enrollment = computed(() => student.value?.history.find((h) => h.intake === school.intakeId && h.payment))
const classes = ref([])
const choices = computed(() => classes.value.filter(
  (c) => c.building === enrollment.value?.building && c.level === enrollment.value?.level))
const chosen = ref(null)
const classSaved = ref(false)
async function saveClass() {
  error.value = ''
  try {
    await api(`enrollments/${enrollment.value.id}`, { method: 'PATCH', body: { school_class: chosen.value } })
    await load()
    classSaved.value = true
  } catch (e) {
    error.value = e.message
  }
}

async function load() {
  classSaved.value = false
  try {
    classes.value = await api('classes', { query: { intake: school.intakeId } })
    student.value = await api(`students/${route.params.id}`, { query: { intake: school.intakeId } })
    chosen.value = enrollment.value?.school_class ?? null
  } catch (e) {
    error.value = e.message
  }
}
watch(() => [route.params.id, school.intakeId], () => route.name === 'student' && load(), { immediate: true })

function edit() {
  const { full_name, gender, date_of_birth, phone } = student.value
  form.value = { full_name, gender, date_of_birth, phone }
  fields.value = {}
  error.value = ''
}
async function save() {
  error.value = ''
  try {
    await api(`students/${student.value.id}`, { method: 'PATCH', body: form.value })
    form.value = null
    await load()
  } catch (e) {
    fields.value = e.fields ?? {}
    if (!Object.keys(form.value ?? {}).some((key) => key in fields.value)) error.value = e.message
  }
}
</script>

<template>
  <div class="space-y-8">
    <ErrorNote :message="error" />
    <template v-if="student">
      <div class="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1>{{ student.full_name }}</h1>
          <p class="text-quiet tabular-nums">{{ student.code }}, {{ school.buildingName(student.building) }}</p>
        </div>
        <div class="flex flex-wrap items-center gap-4">
          <p>{{ school.intake.name }}: <strong class="font-semibold">{{ nextStep(student)[0] }}</strong></p>
          <RouterLink v-if="nextStep(student)[1] && !enrollment" :to="nextStep(student)[2]" class="btn" @click="student.building && school.chooseBuilding(student.building)">{{ nextStep(student)[1] }}</RouterLink>
        </div>
      </div>

      <section v-if="enrollment" class="max-w-lg">
        <h2 class="mb-2">Class</h2>
        <form class="panel space-y-3 p-4" @submit.prevent="saveClass">
          <FormField :label="`${school.levelName(enrollment.level)} classes in ${school.buildingName(enrollment.building)}`">
            <select v-model="chosen" class="field" aria-label="Class" @change="classSaved = false">
              <option :value="null">No class yet</option>
              <option v-for="c in choices" :key="c.id" :value="c.id">
                {{ classTime(c) }}, {{ school.teacherName(c.teacher) }} ({{ c.student_count }}{{ c.max_students ? ` of ${c.max_students}` : '' }} students)
              </option>
            </select>
          </FormField>
          <p v-if="!choices.length" class="text-quiet">There is no such class yet. Add it in <RouterLink :to="{ name: 'classes' }" class="underline">Classes</RouterLink>.</p>
          <div class="flex items-center gap-3">
            <button class="btn" :disabled="chosen === enrollment.school_class">Save class</button>
            <span v-if="classSaved" role="status" class="text-board">Saved</span>
          </div>
        </form>
      </section>

      <section class="max-w-lg">
        <h2 class="mb-2">Details</h2>
        <form v-if="form" class="panel space-y-4 p-4" @submit.prevent="save">
          <StudentFields v-model="form" :errors="fields" />
          <div class="flex gap-3">
            <button class="btn">Save details</button>
            <button type="button" class="btn-plain" @click="form = null">Cancel</button>
          </div>
        </form>
        <div v-else class="panel p-4">
          <dl class="space-y-2">
            <div class="flex"><dt class="w-36 text-quiet">Gender</dt><dd>{{ { F: 'Female', M: 'Male' }[student.gender] ?? 'Not written' }}</dd></div>
            <div class="flex"><dt class="w-36 text-quiet">Date of birth</dt><dd>{{ day(student.date_of_birth) }}</dd></div>
            <div class="flex"><dt class="w-36 text-quiet">Phone</dt><dd>{{ student.phone }}</dd></div>
          </dl>
          <button class="btn-plain mt-4" @click="edit">Edit details</button>
        </div>
      </section>

      <section>
        <h2 class="mb-2">History</h2>
        <div class="panel overflow-x-auto">
          <table class="table">
            <thead><tr><th>Intake</th><th>Kind</th><th>Building</th><th>Level</th><th>Test score</th><th>Status</th><th>Paid</th></tr></thead>
            <tbody>
              <tr v-for="h in student.history" :key="h.id">
                <td>{{ intakeName(h.intake) }}</td>
                <td>{{ h.kind === 'new' ? 'New' : 'Old' }}</td>
                <td class="whitespace-nowrap">{{ school.buildingName(h.building) }}</td>
                <td class="whitespace-nowrap">{{ school.levelName(h.level) || '–' }}</td>
                <td class="tabular-nums">{{ h.test_score ?? '–' }}</td>
                <td>{{ stages[h.stage] }}</td>
                <td class="tabular-nums">
                  <template v-if="h.payment">{{ money(h.payment.total, school.currency) }}<br /><span class="text-quiet">{{ h.payment.receipt_no }}, {{ day(h.payment.paid_at) }}</span><br /><RouterLink :to="{ name: 'receipt', params: { id: h.id } }" target="_blank" class="underline">Print receipt</RouterLink></template>
                  <template v-else>–</template>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
  </div>
</template>
