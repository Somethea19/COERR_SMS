<script setup>
// SALARIES: boss and admin only. Records what each teacher was paid for a month.
import { computed, nextTick, ref, watch } from 'vue'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import FormField from '../components/FormField.vue'
import { day, money } from '../format'
import { useSchool } from '../stores/school'

const school = useSchool()
const now = new Date()
const month = ref(`${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`)
const paid = ref([])
const loaded = ref(false)
const error = ref('')
const monthName = computed(() => new Date(`${month.value}-01T00:00`).toLocaleDateString('en-GB', { month: 'long', year: 'numeric' }))

let latest = 0
async function load() {
  const request = ++latest
  loaded.value = false
  if (!month.value) return
  try {
    const data = await api('salaries', { query: { month: month.value } })
    if (request !== latest) return
    paid.value = data
    loaded.value = true
    error.value = ''
  } catch (e) {
    if (request === latest) error.value = e.message
  }
}
watch(month, load, { immediate: true })

const rows = computed(() => school.teachers
  .map((t) => ({ ...t, salary: paid.value.find((p) => p.teacher === t.id) }))
  .filter((t) => t.is_active || t.salary))
const total = computed(() => paid.value.reduce((sum, p) => sum + Number(p.amount), 0))

const dialog = ref(null)
const target = ref(null)
const payError = ref('')
const busy = ref(false)
async function open(teacher) {
  target.value = { teacher, amount: teacher.monthly_salary ?? '', note: '' }
  payError.value = ''
  await nextTick()
  dialog.value.showModal()
}
async function pay() {
  const { teacher, amount, note } = target.value
  busy.value = true
  payError.value = ''
  try {
    await api('salaries', { method: 'POST', body: { teacher: teacher.id, month: `${month.value}-01`, amount, note } })
    dialog.value.close()
    await Promise.all([load(), school.load()])
  } catch (e) {
    payError.value = e.message
  }
  busy.value = false
}
</script>

<template>
  <div class="space-y-6">
    <h1>Teacher salaries</h1>
    <div class="flex flex-wrap items-end justify-between gap-4">
      <label><span class="label">Month</span><input v-model="month" type="month" class="field" required /></label>
      <p v-if="loaded">Paid for {{ monthName }}: <strong class="font-semibold tabular-nums">{{ money(total, school.currency) }}</strong></p>
    </div>
    <ErrorNote :message="error" />
    <template v-if="loaded">
      <div v-if="rows.length" class="panel overflow-x-auto">
        <table class="table">
          <thead><tr><th>Teacher</th><th>Salary</th><th>Paid on</th><th>Note</th><th></th></tr></thead>
          <tbody>
            <tr v-for="t in rows" :key="t.id">
              <td><span class="font-medium">{{ t.full_name }}</span><br /><span class="text-quiet">{{ t.phone }}</span></td>
              <template v-if="t.salary">
                <td class="tabular-nums">{{ money(t.salary.amount, school.currency) }}</td>
                <td class="whitespace-nowrap">{{ day(t.salary.paid_at) }}</td>
                <td>{{ t.salary.note || '–' }}</td>
                <td class="text-right font-medium text-board">Paid</td>
              </template>
              <template v-else>
                <td class="tabular-nums">{{ t.monthly_salary ? money(t.monthly_salary, school.currency) : 'Not set' }}</td>
                <td colspan="2" class="text-quiet">Not paid yet</td>
                <td class="text-right"><button class="btn" @click="open(t)">Record salary</button></td>
              </template>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else class="panel p-6 text-quiet">No teachers yet. Add them in <RouterLink :to="{ name: 'teachers' }" class="underline">Teachers</RouterLink>.</p>
    </template>

    <dialog ref="dialog" @close="target = null">
      <form v-if="target" class="space-y-4" @submit.prevent="pay">
        <div>
          <h2>{{ target.teacher.full_name }}</h2>
          <p class="text-quiet">Salary for {{ monthName }}</p>
        </div>
        <FormField :label="`Amount in ${school.currency}`" :hint="target.teacher.monthly_salary ? 'Their fixed monthly salary.' : 'No monthly salary is set. You can set it in Teachers.'">
          <input v-model="target.amount" type="number" min="0.01" step="0.01" class="field" required />
        </FormField>
        <FormField label="Note (optional)"><input v-model="target.note" class="field" maxlength="200" /></FormField>
        <ErrorNote :message="payError" />
        <div class="flex gap-3">
          <button type="button" class="btn-plain flex-1" @click="dialog.close()">Cancel</button>
          <button class="btn flex-1" :disabled="busy">Save as paid</button>
        </div>
      </form>
    </dialog>
  </div>
</template>
