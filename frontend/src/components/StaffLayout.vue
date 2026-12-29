<script setup>
// The header of every staff page: building buttons, intake, menu and Log out.
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useSchool } from '../stores/school'
import { useSession } from '../stores/session'
import ErrorNote from './ErrorNote.vue'

const school = useSchool()
const session = useSession()
const router = useRouter()
const error = ref('')

// The server also blocks salaries for everyone except the boss and admin.
// THE MENU. Each line is [name in router.js, text on the screen]. Move a line to change the order.
const links = [
  ['desk', 'Front desk'],
  ['register', 'Register'],
  ['test-results', 'Test results'],
  ['payments', 'Payments'],
  ['students', 'Students'],
  ['levels', 'Levels'],
  ['classes', 'Classes'],
  ['teachers', 'Teachers'],
  ...(session.user?.is_boss ? [['salaries', 'Salaries']] : []),
  ['intakes', 'Intakes'],
  ['setup', 'Setup'],
]

onMounted(() => school.load().catch((e) => { error.value = e.message }))

async function logout() {
  try {
    await session.logout()
    school.$reset()
    router.push({ name: 'login' })
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <div class="min-h-screen">
    <header class="bg-board text-white">
      <div class="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
        <RouterLink to="/" class="text-lg font-semibold">COERR</RouterLink>
        <div v-if="school.buildings.length" class="flex gap-1 rounded-md bg-board-dark p-1" role="group" aria-label="Building">
          <button
            v-for="b in school.buildings" :key="b.id" :aria-pressed="b.id === school.buildingId"
            class="min-h-9 min-w-12 rounded px-3 font-semibold"
            :class="b.id === school.buildingId ? 'bg-chalk text-ink' : 'hover:bg-board'"
            @click="school.chooseBuilding(b.id)"
          >{{ b.name }}</button>
        </div>
        <label v-if="school.intakes.length" class="flex min-w-0 items-center gap-2">
          <span class="text-sm">Intake</span>
          <select v-model="school.intakeId" class="min-h-9 min-w-0 rounded-md bg-board-dark px-2">
            <option v-for="i in school.intakes" :key="i.id" :value="i.id">{{ i.name }}</option>
          </select>
        </label>
        <div class="ml-auto flex items-center gap-4">
          <span>{{ session.user?.username }}</span>
          <button class="min-h-9 underline-offset-4 hover:underline" @click="logout">Log out</button>
        </div>
      </div>
      <nav class="mx-auto flex max-w-6xl gap-1 overflow-x-auto px-2">
        <RouterLink
          v-for="[name, label] in links" :key="name" :to="{ name }"
          class="border-b-4 border-transparent px-3 py-2 whitespace-nowrap hover:border-white/40"
          exact-active-class="!border-chalk font-semibold"
        >{{ label }}</RouterLink>
      </nav>
    </header>
    <main class="mx-auto max-w-6xl px-4 py-8">
      <ErrorNote :message="error" class="mb-6" />
      <RouterView v-if="school.loaded" />
      <p v-else-if="!error" class="text-quiet">Loading…</p>
    </main>
  </div>
</template>
