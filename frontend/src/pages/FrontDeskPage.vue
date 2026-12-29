<script setup>
// FRONT DESK: search for a student, see their next step, and see the numbers for the building.
// The text and button for each step come from nextStep in format.js.
import { computed, ref, watch } from 'vue'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import NoIntake from '../components/NoIntake.vue'
import { day, money, nextStep } from '../format'
import { useSchool } from '../stores/school'

const school = useSchool()
const summary = ref(null)
const error = ref('')

watch([() => school.intakeId, () => school.buildingId], async ([id, building]) => {
  if (!id) return
  try {
    const data = await api(`intakes/${id}/summary`, { query: { building } })
    if (id === school.intakeId && building === school.buildingId) [summary.value, error.value] = [data, '']
  } catch (e) {
    error.value = e.message
  }
}, { immediate: true })

const search = ref('')
const found = ref(null) // null until a search has finished
let latest = 0
let timer
watch([search, () => school.intakeId], () => {
  clearTimeout(timer)
  const request = ++latest
  if (!search.value.trim()) return (found.value = null)
  timer = setTimeout(async () => {
    try {
      const data = await api('students', { query: { intake: school.intakeId, search: search.value } })
      if (request === latest) [found.value, error.value] = [data, '']
    } catch (e) {
      if (request === latest) error.value = e.message
    }
  }, 250)
})

// This building's students first, then matches from the other buildings.
const results = computed(() => found.value && [
  ['', found.value.filter((s) => s.building === school.buildingId)],
  ['In other buildings', found.value.filter((s) => s.building !== school.buildingId)],
].filter(([, students]) => students.length))

const dates = computed(() => [
  ['Registration', `${day(school.intake.registration_opens)} to ${day(school.intake.registration_closes)}`],
  ['Level test', day(school.intake.test_date)],
  ['Old students pay', day(school.intake.old_payment_date)],
  ['New students pay', day(school.intake.new_payment_date)],
])

// The number boxes. Each line is [text, number, page to open].
const groups = computed(() => summary.value && [
  { title: 'New students', steps: [
    ['Waiting for test result', summary.value.new_waiting_test, { name: 'test-results' }],
    ['Waiting for payment', summary.value.new_waiting_payment, { name: 'payments', query: { kind: 'new' } }],
    ['Enrolled', summary.value.new_enrolled, { name: 'students', query: { kind: 'new', stage: 'enrolled' } }],
  ] },
  { title: 'Old students', steps: [
    ['Not back yet', summary.value.returning_not_added, { name: 'payments', query: { kind: 'old' } }],
    ['Waiting for payment', summary.value.old_waiting_payment, { name: 'payments', query: { kind: 'old' } }],
    ['Enrolled', summary.value.old_enrolled, { name: 'students', query: { kind: 'old', stage: 'enrolled' } }],
  ] },
])

const missingFees = computed(() => school.fees.length < school.buildings.length * 2)
</script>

<template>
  <NoIntake v-if="!school.intake" />
  <div v-else class="space-y-8">
    <div class="flex flex-wrap items-baseline justify-between gap-2">
      <h1>{{ school.building?.name }}, {{ school.intake.name }}</h1>
      <p v-if="summary">Fees collected: <strong class="font-semibold tabular-nums">{{ money(summary.collected, school.currency) }}</strong></p>
    </div>
    <ErrorNote :message="error" />
    <p v-if="!school.levels.length || missingFees" class="rounded-md bg-chalk/25 px-4 py-3">
      Before the test and payment days, add your levels and all building fees in
      <RouterLink :to="{ name: 'setup' }" class="font-semibold underline">Setup</RouterLink>.
    </p>

    <section class="space-y-3">
      <div class="flex flex-wrap items-end gap-3">
        <label class="min-w-0 flex-1 basis-72">
          <span class="label">Find a student</span>
          <input v-model="search" type="search" class="field !min-h-12 text-lg" placeholder="Name, phone or student number" autofocus />
        </label>
        <RouterLink :to="{ name: 'register' }" class="btn !min-h-12">Register new student</RouterLink>
      </div>
      <template v-for="[title, students] in results" :key="title">
      <h2 v-if="title">{{ title }}</h2>
      <ul class="panel divide-y divide-line">
        <li v-for="s in students" :key="s.id" class="flex flex-wrap items-center gap-x-6 gap-y-2 p-4">
          <div class="min-w-48 flex-1">
            <RouterLink :to="{ name: 'student', params: { id: s.id } }" class="font-medium underline">{{ s.full_name }}</RouterLink>
            <p class="text-quiet tabular-nums">{{ s.code }}, {{ s.phone }}<template v-if="title">, {{ school.buildingName(s.building) }}</template></p>
          </div>
          <p class="min-w-48">{{ nextStep(s)[0] }}</p>
          <RouterLink v-if="nextStep(s)[1]" :to="nextStep(s)[2]" class="btn sm:w-44" @click="s.building && school.chooseBuilding(s.building)">{{ nextStep(s)[1] }}</RouterLink>
          <span v-else class="sm:w-44"></span>
        </li>
      </ul>
      </template>
      <p v-if="found?.length === 20" class="text-quiet">Showing the first 20. Type more to narrow the search.</p>
      <p v-if="found && !found.length" class="panel p-4 text-quiet">No student found. If they are new, register them.</p>
    </section>

    <p v-if="summary?.without_class" class="rounded-md bg-chalk/25 px-4 py-3">
      Paid students with no class yet: {{ summary.without_class }}.
      <RouterLink :to="{ name: 'classes' }" class="font-semibold underline">Put them in classes</RouterLink>
    </p>

    <section v-for="group in groups" :key="group.title">
      <h2 class="mb-2">{{ group.title }}</h2>
      <div class="panel grid divide-line max-sm:divide-y sm:grid-cols-3 sm:divide-x">
        <RouterLink v-for="[label, count, to] in group.steps" :key="label" :to="to" class="p-4 hover:bg-board-soft">
          <span class="block text-3xl font-semibold tabular-nums">{{ count }}</span>
          <span class="text-quiet">{{ label }}</span>
        </RouterLink>
      </div>
    </section>

    <section>
      <div class="mb-2 flex items-baseline justify-between">
        <h2>Dates</h2>
        <RouterLink :to="{ name: 'intakes' }" class="text-board underline">Change dates</RouterLink>
      </div>
      <dl class="panel divide-y divide-line">
        <div v-for="[label, value] in dates" :key="label" class="flex flex-wrap gap-x-4 px-4 py-3">
          <dt class="w-40 text-quiet">{{ label }}</dt>
          <dd>{{ value }}</dd>
        </div>
      </dl>
    </section>
  </div>
</template>
