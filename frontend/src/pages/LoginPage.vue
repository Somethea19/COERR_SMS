<script setup>
// LOGIN page.
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ErrorNote from '../components/ErrorNote.vue'
import FormField from '../components/FormField.vue'
import { useSession } from '../stores/session'

const session = useSession()
const route = useRoute()
const router = useRouter()
const username = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  busy.value = true
  error.value = ''
  try {
    await session.login(username.value, password.value)
    router.push(String(route.query.next ?? '/'))
  } catch (e) {
    error.value = e.message
  }
  busy.value = false
}
</script>

<template>
  <main class="grid min-h-screen place-items-center bg-board p-4">
    <form class="w-full max-w-sm space-y-5 rounded-lg bg-white p-6" @submit.prevent="submit">
      <div>
        <h1>COERR English School</h1>
        <p class="text-quiet">Staff login</p>
      </div>
      <FormField label="Username"><input v-model="username" class="field" required autocomplete="username" /></FormField>
      <FormField label="Password">
        <input v-model="password" type="password" class="field" required autocomplete="current-password" />
      </FormField>
      <ErrorNote :message="error" />
      <button class="btn w-full" :disabled="busy">Log in</button>
    </form>
  </main>
</template>
