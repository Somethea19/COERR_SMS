<script setup>
// REGISTER: add a new student to the building chosen at the top.
// The boxes are in components/StudentFields.vue.
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import NoIntake from '../components/NoIntake.vue'
import StudentFields from '../components/StudentFields.vue'
import { day } from '../format'
import { useSchool } from '../stores/school'

const school = useSchool()
const route = useRoute()
// An empty form. A new box needs its name here too.
const blank = () => ({ full_name: '', gender: '', date_of_birth: '', phone: '' })
const form = ref(blank())
const done = ref(null)
const saving = ref(false)
const error = ref('')
const fields = ref({})

// "Register again" fills in a student who registered before but never paid.
onMounted(async () => {
  if (!route.query.student || !school.intakeId) return
  try {
    const { full_name, gender, date_of_birth, phone } = await api(`students/${route.query.student}`, { query: { intake: school.intakeId } })
    form.value = { full_name, gender, date_of_birth, phone }
  } catch (e) {
    error.value = e.message
  }
})

async function submit() {
  saving.value = true
  error.value = ''
  fields.value = {}
  try {
    done.value = await api('register', { method: 'POST', body: { ...form.value, intake: school.intakeId, building: school.buildingId } })
    form.value = blank()
  } catch (e) {
    fields.value = e.fields ?? {}
    // Problems with one box are shown under that box.
    if (!Object.keys(form.value).some((key) => key in fields.value)) error.value = e.message
  }
  saving.value = false
}
</script>

<template>
  <NoIntake v-if="!school.intake" />

  <div v-else-if="done" class="panel max-w-lg p-6">
    <h1>{{ done.student.full_name }} is registered in {{ school.buildingName(done.building) }}</h1>
    <p class="mt-4">Student number</p>
    <p class="text-4xl font-semibold text-board tabular-nums">{{ done.student.code }}</p>
    <p class="mt-4">Tell the student this number and the test date: <strong class="font-semibold">{{ day(school.intake.test_date) }}</strong>.</p>
    <div class="mt-6 flex flex-wrap gap-3">
      <button class="btn" @click="done = null">Register another student</button>
      <RouterLink to="/" class="btn-plain">Front desk</RouterLink>
    </div>
  </div>

  <div v-else-if="!school.intake.is_open" class="panel max-w-lg p-6">
    <h1>Registration is not open</h1>
    <p class="mt-2">{{ school.intake.name }} takes new students from {{ day(school.intake.registration_opens) }} to {{ day(school.intake.registration_closes) }}.</p>
    <p class="mt-2 text-quiet">Old students do not register. Take their payment in Payments.</p>
    <RouterLink :to="{ name: 'intakes' }" class="btn-plain mt-4">Change dates</RouterLink>
  </div>

  <form v-else class="max-w-lg space-y-5" @submit.prevent="submit">
    <div>
      <h1>Register new student in {{ school.building?.name }}</h1>
      <p class="text-quiet">For {{ school.intake.name }}, open until {{ day(school.intake.registration_closes) }}.</p>
    </div>
    <StudentFields v-model="form" :errors="fields" />
    <ErrorNote :message="error" />
    <button class="btn w-full" :disabled="saving">{{ saving ? 'Registering…' : `Register in ${school.building?.name}` }}</button>
  </form>
</template>
