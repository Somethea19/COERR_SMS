<script setup>
// CLASSES: the timetable of the chosen building.
import { computed, ref, watch } from 'vue'
import { api } from '../api'
import ClassForm from '../components/ClassForm.vue'
import ErrorNote from '../components/ErrorNote.vue'
import NoIntake from '../components/NoIntake.vue'
import { clock } from '../format'
import { useSchool } from '../stores/school'

const school = useSchool()
const classes = ref([])
const loaded = ref(false)
const adding = ref(false)
const error = ref('')
const level = ref('')
const teacher = ref('')

async function load() {
  if (!school.intakeId) return
  try {
    classes.value = await api('classes', { query: { intake: school.intakeId } })
    error.value = ''
  } catch (e) {
    error.value = e.message
  }
  loaded.value = true
}
watch(() => school.intakeId, load, { immediate: true })

const groups = computed(() => [['weekday', 'Monday to Friday'], ['weekend', 'Saturday and Sunday']].map(([days, title]) => ({
  title,
  rows: classes.value.filter((c) => c.days === days && c.building === school.buildingId
    && (!level.value || c.level === level.value) && (!teacher.value || c.teacher === teacher.value)),
})).filter((g) => g.rows.length))
</script>

<template>
  <NoIntake v-if="!school.intake" />
  <div v-else class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <h1>Classes in {{ school.building?.name }}, {{ school.intake.name }}</h1>
      <button v-if="!adding" class="btn" @click="adding = true">New class</button>
    </div>
    <ClassForm v-if="adding" :classes="classes" @saved="adding = false; load()" @cancel="adding = false" />
    <div class="grid gap-3 sm:grid-cols-2">
      <select v-model="level" class="field" aria-label="Level">
        <option value="">All levels</option>
        <option v-for="l in school.levels" :key="l.id" :value="l.id">{{ l.name }}</option>
      </select>
      <select v-model="teacher" class="field" aria-label="Teacher">
        <option value="">All teachers</option>
        <option v-for="t in school.teachers" :key="t.id" :value="t.id">{{ t.full_name }}</option>
      </select>
    </div>
    <ErrorNote :message="error" />

    <section v-for="g in groups" :key="g.title">
      <h2 class="mb-2">{{ g.title }}</h2>
      <div class="panel overflow-x-auto">
        <table class="table">
          <thead><tr><th>Time</th><th>Level</th><th>Room</th><th>Teacher</th><th>Students</th><th></th></tr></thead>
          <tbody>
            <tr v-for="c in g.rows" :key="c.id">
              <td class="whitespace-nowrap tabular-nums">{{ clock(c.start_time) }} to {{ clock(c.end_time) }}</td>
              <td class="font-medium">{{ school.levelName(c.level) }}</td>
              <td>{{ c.room || '–' }}</td>
              <td :class="!c.teacher && 'text-quiet'">{{ school.teacherName(c.teacher) }}</td>
              <td class="tabular-nums">{{ c.student_count }}{{ c.max_students ? ` of ${c.max_students}` : '' }}</td>
              <td class="text-right"><RouterLink :to="{ name: 'class', params: { id: c.id } }" class="btn-plain">Open</RouterLink></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
    <p v-if="loaded && !groups.length && !error" class="panel p-6 text-quiet">{{ classes.some((c) => c.building === school.buildingId) ? 'No classes match.' : 'No classes in this building yet. Add the first one with New class.' }}</p>
  </div>
</template>
