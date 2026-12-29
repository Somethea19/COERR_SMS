<script setup>
// The form to add or change a class.
import { computed, ref, watch } from 'vue'
import { api } from '../api'
import { clock } from '../format'
import { useSchool } from '../stores/school'
import ErrorNote from './ErrorNote.vue'
import FormField from './FormField.vue'

const props = defineProps({ value: Object, classes: { type: Array, default: () => [] } })
const emit = defineEmits(['saved', 'cancel'])
const school = useSchool()
const form = ref(props.value
  ? { ...props.value, start_time: props.value.start_time.slice(0, 5), teacher: props.value.teacher ?? '', max_students: props.value.max_students ?? '' }
  : { level: '', days: 'weekday', start_time: '', teacher: '', room: '', max_students: '' })
const fields = ref({})
const error = ref('')
const building = computed(() => props.value?.building ?? school.buildingId)
const hasStudents = computed(() => props.value?.student_count > 0)

// Weekday lessons run every hour from 11:00 to 20:00. Weekends have two lessons, 12:30 to 17:30.
// These must match STARTS in backend/school/models.py.
const starts = computed(() => (form.value.days === 'weekday'
  ? Array.from({ length: 9 }, (_, i) => `${11 + i}:00`)
  : ['12:30', '15:00']))
watch(starts, (list) => { if (!list.includes(form.value.start_time)) form.value.start_time = '' })

const teachers = computed(() => school.teachers.filter((t) => t.is_active || t.id === props.value?.teacher))
// Only a warning. Staff can still save.
const sameLevel = computed(() => props.classes.some((c) => c.id !== props.value?.id
  && c.level === form.value.level && c.building === building.value
  && c.days === form.value.days && c.start_time.slice(0, 5) === form.value.start_time))

async function save() {
  const { level, days, start_time, teacher, room, max_students } = form.value
  const body = { level, days, start_time, room, teacher: teacher || null, max_students: max_students || null }
  fields.value = {}
  error.value = ''
  try {
    const id = props.value?.id
    const saved = await api(id ? `classes/${id}` : 'classes', id
      ? { method: 'PATCH', body }
      : { method: 'POST', body: { ...body, intake: school.intakeId, building: building.value } })
    emit('saved', saved)
  } catch (e) {
    fields.value = e.fields ?? {}
    if (!Object.keys(body).some((key) => key in fields.value)) error.value = e.message
  }
}
</script>

<template>
  <form class="panel space-y-4 p-6" @submit.prevent="save">
    <h2>{{ value ? 'Change class' : 'New class' }} in {{ school.buildingName(building) }}</h2>
    <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <FormField label="Level" :error="fields.level">
        <select v-model="form.level" class="field" required :disabled="hasStudents">
          <option value="" disabled>Choose</option>
          <option v-for="l in school.levels" :key="l.id" :value="l.id">{{ l.name }}</option>
        </select>
      </FormField>
      <FormField label="Days">
        <select v-model="form.days" class="field">
          <option value="weekday">Mon-Fri, 1 hour</option>
          <option value="weekend">Sat-Sun, 2 hours 30 minutes</option>
        </select>
      </FormField>
      <FormField label="Starts at" :error="fields.start_time">
        <select v-model="form.start_time" class="field" required>
          <option value="" disabled>Choose</option>
          <option v-for="s in starts" :key="s" :value="s">{{ clock(s) }}</option>
        </select>
      </FormField>
      <FormField label="Teacher (optional)" :error="fields.teacher">
        <select v-model="form.teacher" class="field">
          <option value="">No teacher yet</option>
          <option v-for="t in teachers" :key="t.id" :value="t.id">{{ t.full_name }}</option>
        </select>
      </FormField>
      <FormField label="Room (optional)" :error="fields.room">
        <input v-model="form.room" class="field" maxlength="50" />
      </FormField>
      <FormField label="Most students (optional)" :error="fields.max_students">
        <input v-model="form.max_students" type="number" min="1" max="999" class="field" />
      </FormField>
    </div>
    <p v-if="hasStudents" class="text-quiet">The level cannot change while the class has students.</p>
    <p v-if="sameLevel" class="rounded-md bg-chalk/25 px-3 py-2">This building already has a class for this level at this time. You can still save.</p>
    <ErrorNote :message="error" />
    <div class="flex gap-3">
      <button class="btn">Save class</button>
      <button type="button" class="btn-plain" @click="emit('cancel')">Cancel</button>
    </div>
  </form>
</template>
