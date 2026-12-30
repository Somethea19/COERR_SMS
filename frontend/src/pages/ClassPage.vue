<script setup>
// ONE CLASS: its students, and the paid students who still need a class.
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api'
import ClassForm from '../components/ClassForm.vue'
import ErrorNote from '../components/ErrorNote.vue'
import PageButtons from '../components/PageButtons.vue'
import { classTime } from '../format'
import { useSchool } from '../stores/school'
import { useEnrollments } from '../useEnrollments'

const school = useSchool()
const router = useRouter()
const { id } = useRoute().params
const item = ref(null)
const editing = ref(false)
const error = ref('')

async function load() {
  try {
    item.value = await api(`classes/${id}`)
    school.chooseBuilding(item.value.building)
    school.intakeId = item.value.intake
  } catch (e) {
    error.value = e.message
  }
}
load()

// Choosing another building or intake leaves this class.
watch(() => [school.buildingId, school.intakeId], ([building, intake]) => {
  if (item.value && (building !== item.value.building || intake !== item.value.intake)) router.push({ name: 'classes' })
})

const inside = useEnrollments(() => ({ intake: item.value?.intake, school_class: id }))
const outside = useEnrollments(() => ({
  intake: item.value?.intake, building: item.value?.building, level: item.value?.level, stage: 'enrolled', school_class: 'none',
}))

async function run(work) {
  error.value = ''
  try {
    await work()
  } catch (e) {
    error.value = e.message
    return false
  }
  return true
}
async function place(row, school_class) {
  await run(() => api(`enrollments/${row.id}`, { method: 'PATCH', body: { school_class } }))
  await Promise.all([load(), inside.reload(), outside.reload()])
}
async function remove() {
  if (!confirm('Delete this class?')) return
  if (await run(() => api(`classes/${id}`, { method: 'DELETE' }))) router.push({ name: 'classes' })
}
</script>

<template>
  <div class="space-y-8">
    <ErrorNote :message="error" />
    <template v-if="item">
      <ClassForm v-if="editing" :value="item" @saved="editing = false; load()" @cancel="editing = false" />
      <div v-else class="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1>{{ school.levelName(item.level) }} in {{ school.buildingName(item.building) }}</h1>
          <p>{{ classTime(item) }}</p>
          <p class="text-quiet">{{ school.teacherName(item.teacher) }}<template v-if="item.room">, room {{ item.room }}</template></p>
        </div>
        <div class="flex gap-3">
          <button class="btn-plain" @click="editing = true">Edit class</button>
          <button v-if="!item.student_count" class="btn-plain" @click="remove">Delete class</button>
        </div>
      </div>

      <section>
        <h2 class="mb-2">Students in this class: {{ item.student_count }}{{ item.max_students ? ` of ${item.max_students}` : '' }}</h2>
        <ul v-if="inside.rows.length" class="panel divide-y divide-line">
          <li v-for="row in inside.rows" :key="row.id" class="flex flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
            <span class="w-20 tabular-nums">{{ row.student.code }}</span>
            <RouterLink :to="{ name: 'student', params: { id: row.student.id } }" class="min-w-40 flex-1 font-medium underline">{{ row.student.full_name }}</RouterLink>
            <span class="tabular-nums">{{ row.student.phone }}</span>
            <button class="btn-plain" :aria-label="`Take ${row.student.full_name} out`" @click="place(row, null)">Take out</button>
          </li>
        </ul>
        <p v-else class="panel p-4 text-quiet">No students yet.</p>
        <PageButtons :list="inside" />
      </section>

      <section>
        <h2>Paid {{ school.levelName(item.level) }} students with no class in {{ school.buildingName(item.building) }}</h2>
        <ul v-if="outside.rows.length" class="panel mt-2 divide-y divide-line">
          <li v-for="row in outside.rows" :key="row.id" class="flex flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
            <span class="w-20 tabular-nums">{{ row.student.code }}</span>
            <span class="min-w-40 flex-1 font-medium">{{ row.student.full_name }}</span>
            <span class="tabular-nums">{{ row.student.phone }}</span>
            <button class="btn" :aria-label="`Add ${row.student.full_name}`" @click="place(row, item.id)">Add</button>
          </li>
        </ul>
        <p v-else class="panel mt-2 p-4 text-quiet">Nobody is waiting for this level.</p>
        <PageButtons :list="outside" />
      </section>
    </template>
  </div>
</template>
