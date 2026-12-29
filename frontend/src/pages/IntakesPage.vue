<script setup>
// INTAKES: the dates of each six-month round, the same for all buildings.
import { ref } from 'vue'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import FormField from '../components/FormField.vue'
import { day } from '../format'
import { useSchool } from '../stores/school'

const school = useSchool()
const form = ref(null)
const fields = ref({})
const error = ref('')

// Each line is [name in the database, text, must be filled in, hint].
const dateFields = [
  ['registration_opens', 'Registration opens', true, 'At least six months after the last intake opened.'],
  ['registration_closes', 'Registration closes', true, ''],
  ['test_date', 'Level test', false, 'You can set this later.'],
  ['old_payment_date', 'Old students pay', false, 'You can set this later.'],
  ['new_payment_date', 'New students pay', false, 'After the test, when levels are known.'],
]

function edit(intake) {
  form.value = intake ? { ...intake } : { name: '', ...Object.fromEntries(dateFields.map(([key]) => [key, ''])) }
  fields.value = {}
  error.value = ''
}

async function save() {
  const { id, name } = form.value
  const body = { name, ...Object.fromEntries(dateFields.map(([key]) => [key, form.value[key] || null])) }
  fields.value = {}
  error.value = ''
  try {
    const saved = await api(id ? `intakes/${id}` : 'intakes', { method: id ? 'PATCH' : 'POST', body })
    await school.load()
    if (!id) school.intakeId = saved.id
    form.value = null
  } catch (e) {
    fields.value = e.fields ?? {}
    if (!Object.keys(body).some((key) => key in fields.value)) error.value = e.message
  }
}
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h1>Intakes</h1>
        <p class="text-quiet">The school takes new students once every six months. These dates are for all buildings.</p>
      </div>
      <button v-if="!form" class="btn" @click="edit()">New intake</button>
    </div>

    <form v-if="form" class="panel space-y-4 p-6" @submit.prevent="save">
      <h2>{{ form.id ? 'Change intake' : 'New intake' }}</h2>
      <FormField label="Name" hint="For example: January 2027" :error="fields.name">
        <input v-model="form.name" class="field max-w-sm" required maxlength="100" />
      </FormField>
      <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <FormField v-for="[key, label, required, hint] in dateFields" :key="key" :label="label" :hint="hint" :error="fields[key]">
          <input v-model="form[key]" type="date" class="field" :required="required" />
        </FormField>
      </div>
      <ErrorNote :message="error" />
      <div class="flex gap-3">
        <button class="btn">Save intake</button>
        <button type="button" class="btn-plain" @click="form = null">Cancel</button>
      </div>
    </form>

    <div v-if="school.intakes.length" class="panel overflow-x-auto">
      <table class="table">
        <thead><tr><th>Name</th><th>Registration</th><th>Level test</th><th>Old students pay</th><th>New students pay</th><th></th></tr></thead>
        <tbody>
          <tr v-for="i in school.intakes" :key="i.id">
            <td><span class="font-medium">{{ i.name }}</span><br v-if="i.is_open" /><span v-if="i.is_open" class="text-board">Open now</span></td>
            <td>{{ day(i.registration_opens) }}<br />to {{ day(i.registration_closes) }}</td>
            <td>{{ day(i.test_date) }}</td>
            <td>{{ day(i.old_payment_date) }}</td>
            <td>{{ day(i.new_payment_date) }}</td>
            <td class="text-right"><button class="btn-plain" :aria-label="`Edit ${i.name}`" @click="edit(i)">Edit</button></td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else-if="!form" class="panel p-6 text-quiet">No intakes yet. Create one to open registration.</p>
  </div>
</template>
