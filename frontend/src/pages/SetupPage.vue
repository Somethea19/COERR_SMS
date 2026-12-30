<script setup>
// SETUP: the name and fees of the chosen building, and the list of levels.
import { reactive, ref } from 'vue'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import { useSchool } from '../stores/school'

const school = useSchool()
const error = ref('')
const saved = ref('')
const newLevel = ref('')
const kinds = [['new', 'New student'], ['old', 'Old student']]

// One editable copy per building, holding its name and both fees.
const rows = reactive([])
function reset() {
  rows.splice(0, rows.length, ...school.buildings.map((b) => ({
    id: b.id,
    name: b.name,
    ...Object.fromEntries(kinds.map(([kind]) => {
      const fee = school.fee(b.id, kind)
      return [kind, { id: fee?.id, tuition: fee?.tuition ?? '', book: fee?.book ?? '' }]
    })),
  })))
}
reset()

async function run(message, work) {
  error.value = saved.value = ''
  try {
    await work()
    saved.value = message
  } catch (e) {
    error.value = e.message
  }
  await school.load().catch((e) => { error.value ||= e.message })
}

const saveBuilding = (row) => run(`${row.name} saved.`, async () => {
  await api(`buildings/${row.id}`, { method: 'PATCH', body: { name: row.name } })
  for (const [kind] of kinds) {
    const { id, tuition, book } = row[kind]
    if (tuition === '' && !id) continue // not decided yet
    const body = { building: row.id, kind, tuition, book: book === '' ? 0 : book }
    const fee = await api(id ? `fees/${id}` : 'fees', { method: id ? 'PATCH' : 'POST', body })
    row[kind] = { id: fee.id, tuition: fee.tuition, book: fee.book }
  }
})

const addLevel = () => run(`${newLevel.value} added.`, async () => {
  const order = Math.max(0, ...school.levels.map((l) => l.order)) + 1
  await api('levels', { method: 'POST', body: { name: newLevel.value, order } })
  newLevel.value = ''
})
async function renameLevel(level, input) {
  const name = input.value.trim()
  if (name && name !== level.name) {
    await run('Level renamed.', () => api(`levels/${level.id}`, { method: 'PATCH', body: { name } }))
  }
  input.value = school.levelName(level.id) // shows the old name again if the new one was refused
}
const removeLevel = (level) => confirm(`Remove the level ${level.name}?`) && run(`${level.name} removed.`, () => api(`levels/${level.id}`, { method: 'DELETE' }))
</script>

<template>
  <div class="space-y-8">
    <h1>Setup</h1>
    <p v-if="saved" role="status" class="rounded-md bg-board-soft px-3 py-2 text-board">{{ saved }}</p>
    <ErrorNote :message="error" />

    <section>
      <h2>Building name and fees for {{ school.building?.name }}</h2>
      <p class="mb-3 text-quiet">Amounts in {{ school.currency }}. A new fee applies to later payments only. Receipts already given stay the same.</p>
      <div class="max-w-lg">
        <form v-for="row in rows.filter((r) => r.id === school.buildingId)" :key="row.id" class="panel space-y-4 p-4" @submit.prevent="saveBuilding(row)">
          <label class="block"><span class="label">Building name</span><input v-model="row.name" class="field" required maxlength="100" /></label>
          <fieldset v-for="[kind, label] in kinds" :key="kind">
            <legend class="mb-1 font-semibold">{{ label }}</legend>
            <div class="grid grid-cols-2 gap-3">
              <label><span class="label">School fee</span><input v-model="row[kind].tuition" type="number" min="0" step="0.01" class="field" /></label>
              <label><span class="label">Book</span><input v-model="row[kind].book" type="number" min="0" step="0.01" class="field" /></label>
            </div>
          </fieldset>
          <button class="btn w-full">Save {{ row.name }}</button>
        </form>
      </div>
    </section>

    <section class="max-w-lg">
      <h2>Levels, lowest first</h2>
      <p class="mb-3 text-quiet">The same for all buildings.</p>
      <ol v-if="school.levels.length" class="mb-3 space-y-2">
        <li v-for="level in school.levels" :key="level.id" class="flex gap-2">
          <input :value="level.name" class="field" maxlength="100" :aria-label="`Name of ${level.name}`" @change="renameLevel(level, $event.target)" />
          <button class="btn-plain" :aria-label="`Remove ${level.name}`" @click="removeLevel(level)">Remove</button>
        </li>
      </ol>
      <form class="flex gap-2" @submit.prevent="addLevel">
        <input v-model="newLevel" class="field" required maxlength="100" placeholder="New level name" aria-label="New level name" />
        <button class="btn">Add level</button>
      </form>
    </section>
  </div>
</template>
