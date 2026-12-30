<script setup>
// TEACHERS: the same list for all buildings, because a teacher can work in more than one.
// To add a teacher detail, see "Example 1" in GUIDE.md.
import { computed, ref, watch } from 'vue'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import FormField from '../components/FormField.vue'
import { classTime, day } from '../format'
import { useSchool } from '../stores/school'
import { useSession } from '../stores/session'

const school = useSchool()
const session = useSession()
const form = ref(null)
const fields = ref({})
const error = ref('')
const search = ref('')
const showLeft = ref(false)
const classes = ref([])

watch(() => school.intakeId, async (intake) => {
  if (!intake) return
  try {
    classes.value = await api('classes', { query: { intake } })
  } catch (e) {
    error.value = e.message
  }
}, { immediate: true })

const rows = computed(() => {
  const text = search.value.trim().toLowerCase()
  const phone = text.replace(/[\s().-]/g, '') // phones are saved without spaces and dashes
  return school.teachers
    .filter((t) => (showLeft.value || t.is_active) && (t.full_name.toLowerCase().includes(text) || (phone && t.phone.includes(phone))))
    .map((t) => ({ ...t, classes: classes.value.filter((c) => c.teacher === t.id) }))
})

// Opens the form. A new teacher detail needs its name in both lines below.
function edit(teacher) {
  form.value = teacher
    ? { id: teacher.id, full_name: teacher.full_name, phone: teacher.phone, date_of_birth: teacher.date_of_birth ?? '', is_active: teacher.is_active }
    : { full_name: '', phone: '', date_of_birth: '', is_active: true }
  if (session.user.is_boss) form.value.monthly_salary = teacher?.monthly_salary ?? ''
  fields.value = {}
  error.value = ''
  window.scrollTo(0, 0)
}
async function save() {
  const { id, ...rest } = form.value
  if (rest.monthly_salary === '') rest.monthly_salary = null
  fields.value = {}
  error.value = ''
  try {
    await api(id ? `teachers/${id}` : 'teachers', { method: id ? 'PATCH' : 'POST', body: { ...rest, date_of_birth: rest.date_of_birth || null } })
    form.value = null
    await school.load()
  } catch (e) {
    fields.value = e.fields ?? {}
    if (!Object.keys(rest).some((key) => key in fields.value)) error.value = e.message
  }
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <h1>Teachers</h1>
      <button v-if="!form" class="btn" @click="edit()">New teacher</button>
    </div>

    <form v-if="form" class="panel max-w-lg space-y-4 p-6" @submit.prevent="save">
      <h2>{{ form.id ? 'Change teacher' : 'New teacher' }}</h2>
      <FormField label="Full name" :error="fields.full_name"><input v-model="form.full_name" class="field" required maxlength="150" /></FormField>
      <FormField label="Phone number" :error="fields.phone"><input v-model="form.phone" type="tel" class="field" required maxlength="20" /></FormField>
      <FormField label="Date of birth" :error="fields.date_of_birth"><input v-model="form.date_of_birth" type="date" class="field" /></FormField>
      <FormField v-if="session.user?.is_boss" :label="`Monthly salary in ${school.currency}`" hint="Only the boss and admin can see this." :error="fields.monthly_salary">
        <input v-model="form.monthly_salary" type="number" min="0" step="0.01" class="field" />
      </FormField>
      <label v-if="form.id" class="flex min-h-10 items-center gap-2"><input v-model="form.is_active" type="checkbox" class="size-5 accent-board" /> Works at the school now</label>
      <div class="flex gap-3">
        <button class="btn">Save teacher</button>
        <button type="button" class="btn-plain" @click="form = null">Cancel</button>
      </div>
    </form>
    <ErrorNote :message="error" />

    <div class="flex flex-wrap items-center gap-x-6 gap-y-3">
      <input v-model="search" type="search" class="field max-w-sm" placeholder="Name or phone" aria-label="Search teachers" />
      <label class="flex min-h-10 items-center gap-2"><input v-model="showLeft" type="checkbox" class="size-5 accent-board" /> Show teachers who left</label>
    </div>
    <div v-if="rows.length" class="panel overflow-x-auto">
      <table class="table">
        <thead><tr><th>Teacher</th><th>Date of birth</th><th>Classes in this intake</th><th></th></tr></thead>
        <tbody>
          <tr v-for="t in rows" :key="t.id">
            <td><span class="font-medium">{{ t.full_name }}</span><br /><span class="text-quiet">{{ t.phone }}{{ t.is_active ? '' : ', left the school' }}</span></td>
            <td class="whitespace-nowrap">{{ t.date_of_birth ? day(t.date_of_birth) : '–' }}</td>
            <td>
              <RouterLink v-for="c in t.classes" :key="c.id" :to="{ name: 'class', params: { id: c.id } }" class="block whitespace-nowrap underline">
                {{ school.levelName(c.level) }} in {{ school.buildingName(c.building) }}, {{ classTime(c) }}
              </RouterLink>
              <span v-if="!t.classes.length" class="text-quiet">None</span>
            </td>
            <td class="text-right"><button class="btn-plain" :aria-label="`Edit ${t.full_name}`" @click="edit(t)">Edit</button></td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else class="panel p-6 text-quiet">{{ school.teachers.length ? 'No teachers match.' : 'No teachers yet. Add the first one with New teacher.' }}</p>
  </div>
</template>
