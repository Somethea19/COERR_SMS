<script setup>
// PAYMENTS: old and new students are in separate lists.
// Taking a payment for an old student first adds them to this intake, then pays.
import { computed, nextTick, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import FormField from '../components/FormField.vue'
import NoIntake from '../components/NoIntake.vue'
import PageButtons from '../components/PageButtons.vue'
import { day, feeTotal, money } from '../format'
import { useSchool } from '../stores/school'
import { useEnrollments } from '../useEnrollments'

const school = useSchool()
const route = useRoute()
const router = useRouter()
const search = ref(String(route.query.search ?? ''))
const kind = computed(() => (route.query.kind === 'new' ? 'new' : 'old'))
const list = useEnrollments(() => ({
  intake: school.intakeId, building: school.buildingId, kind: kind.value, stage: 'waiting_payment', search: search.value,
}))
const cash = (amount) => money(amount, school.currency)
const payDate = computed(() => day(school.intake?.[`${kind.value}_payment_date`]))

// Old students come from earlier intakes. They join this one when they come to pay.
const returning = ref([])
const returningError = ref('')
let latest = 0
async function loadReturning() {
  const request = ++latest
  if (kind.value !== 'old' || !school.intakeId) return (returning.value = [])
  try {
    const data = await api('returning-students', { query: { intake: school.intakeId, building: school.buildingId, search: search.value } })
    if (request === latest) [returning.value, returningError.value] = [data, '']
  } catch (e) {
    if (request === latest) returningError.value = e.message
  }
}
let timer
watch([() => school.intakeId, () => school.buildingId, kind, search], () => {
  clearTimeout(timer)
  timer = setTimeout(loadReturning, 250)
}, { immediate: true })

const dialog = ref(null)
const target = ref(null) // {student, enrollment?, building, level}
const receipt = ref(null)
const error = ref('')
const busy = ref(false)
const fee = computed(() => target.value && school.fee(target.value.building, kind.value))

async function open(student, enrollment) {
  target.value = {
    student, enrollment,
    building: enrollment?.building ?? student.last_building,
    level: enrollment?.level ?? student.last_level,
  }
  receipt.value = null
  error.value = ''
  await nextTick()
  dialog.value.showModal()
}

async function pay() {
  const t = target.value
  const total = feeTotal(fee.value) // the amount the cashier sees now
  busy.value = true
  error.value = ''
  try {
    const body = { building: t.building, level: t.level }
    if (!t.enrollment) {
      t.enrollment = await api('enrollments', { method: 'POST', body: { ...body, student: t.student.id, intake: school.intakeId } })
    } else if (t.building !== t.enrollment.building || t.level !== t.enrollment.level) {
      t.enrollment = await api(`enrollments/${t.enrollment.id}`, { method: 'PATCH', body })
    }
    receipt.value = await api(`enrollments/${t.enrollment.id}/pay`, { method: 'POST', body: { total } })
  } catch (e) {
    error.value = e.message
  }
  busy.value = false
  list.reload()
  loadReturning()
}
</script>

<template>
  <NoIntake v-if="!school.intake" />
  <div v-else class="space-y-4">
    <h1>Payments in {{ school.building?.name }}</h1>
    <div class="flex flex-wrap items-center gap-x-6 gap-y-3">
      <div class="inline-flex rounded-md border border-line bg-white p-1" role="group" aria-label="Kind of student">
        <button
          v-for="[value, label] in [['old', 'Old students'], ['new', 'New students']]" :key="value"
          class="min-h-9 rounded px-4 font-medium" :class="kind === value ? 'bg-board text-white' : 'hover:bg-board-soft'"
          :aria-pressed="kind === value" @click="router.replace({ query: { kind: value } })"
        >{{ label }}</button>
      </div>
      <p>Payment day: <strong class="font-semibold">{{ payDate }}</strong></p>
    </div>
    <input v-model="search" type="search" class="field max-w-sm" placeholder="Name, phone or student number" aria-label="Search students" />
    <ErrorNote :message="list.error || returningError" />

    <section v-if="list.rows.length || kind === 'new'">
      <h2 class="mb-2">Waiting for payment</h2>
      <div v-if="list.rows.length" class="panel overflow-x-auto">
        <table class="table">
          <thead><tr><th>Number</th><th>Student</th><th>Level</th><th></th></tr></thead>
          <tbody>
            <tr v-for="row in list.rows" :key="row.id">
              <td class="tabular-nums">{{ row.student.code }}</td>
              <td><span class="font-medium">{{ row.student.full_name }}</span><br /><span class="text-quiet">{{ row.student.phone }}</span></td>
              <td class="whitespace-nowrap">{{ school.levelName(row.level) }}</td>
              <td class="text-right"><button class="btn" @click="open(row.student, row)">Take payment</button></td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else-if="!list.loading && !list.error" class="panel p-6 text-quiet">
        {{ search ? 'No unpaid student matches this search.' : 'No new students are waiting to pay. They appear here after their level is saved in Test results.' }}
      </p>
      <PageButtons :list="list" />
    </section>

    <section v-if="kind === 'old'">
      <h2>Students from earlier intakes</h2>
      <p class="mb-2 text-quiet">Not in this intake yet. Take payment when they come back.</p>
      <div v-if="returning.length" class="panel overflow-x-auto">
        <table class="table">
          <thead><tr><th>Number</th><th>Student</th><th>Last level</th><th></th></tr></thead>
          <tbody>
            <tr v-for="s in returning" :key="s.id">
              <td class="tabular-nums">{{ s.code }}</td>
              <td><span class="font-medium">{{ s.full_name }}</span><br /><span class="text-quiet">{{ s.phone }}</span></td>
              <td class="whitespace-nowrap">{{ school.levelName(s.last_level) }}</td>
              <td class="text-right"><button class="btn" @click="open(s)">Take payment</button></td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else class="panel p-6 text-quiet">{{ search ? 'No old student matches this search.' : 'No old students are left to add.' }}</p>
      <p v-if="returning.length === 20" class="mt-2 text-quiet">Showing the first 20. Search to find others.</p>
    </section>

    <dialog ref="dialog" @close="target = null">
      <template v-if="target && receipt">
        <h2>Paid. {{ target.student.full_name }} is enrolled</h2>
        <dl class="mt-4 space-y-1">
          <div class="flex justify-between"><dt class="text-quiet">Receipt</dt><dd class="tabular-nums">{{ receipt.payment.receipt_no }}</dd></div>
          <div class="flex justify-between"><dt class="text-quiet">Building and level</dt><dd>{{ school.buildingName(receipt.building) }}, {{ school.levelName(receipt.level) }}</dd></div>
          <div class="flex justify-between font-semibold"><dt>Total paid</dt><dd class="tabular-nums">{{ cash(receipt.payment.total) }}</dd></div>
        </dl>
        <div class="mt-6 grid gap-3">
          <RouterLink :to="{ name: 'receipt', params: { id: receipt.id } }" target="_blank" class="btn">Print receipt</RouterLink>
          <RouterLink :to="{ name: 'student', params: { id: target.student.id } }" class="btn-plain">Choose class</RouterLink>
          <button class="btn-plain" @click="dialog.close()">Done</button>
        </div>
      </template>

      <form v-else-if="target" class="space-y-4" @submit.prevent="pay">
        <div>
          <h2>{{ target.student.full_name }}</h2>
          <p class="text-quiet">{{ target.student.code }}, {{ kind }} student</p>
        </div>
        <FormField label="Building">
          <select v-model="target.building" class="field" required>
            <option v-for="b in school.buildings" :key="b.id" :value="b.id">{{ b.name }}</option>
          </select>
        </FormField>
        <FormField label="Level">
          <select v-model="target.level" class="field" required>
            <option v-for="l in school.levels" :key="l.id" :value="l.id">{{ l.name }}</option>
          </select>
        </FormField>
        <dl v-if="fee" class="space-y-1 border-t border-line pt-4 tabular-nums">
          <div class="flex justify-between"><dt>School fee</dt><dd>{{ cash(fee.tuition) }}</dd></div>
          <div class="flex justify-between"><dt>Book</dt><dd>{{ cash(fee.book) }}</dd></div>
          <div class="flex justify-between text-lg font-semibold"><dt>Total</dt><dd>{{ cash(feeTotal(fee)) }}</dd></div>
        </dl>
        <ErrorNote v-else :message="`No ${kind} student fee is set for this building. Add it in Setup.`" />
        <ErrorNote :message="error" />
        <div class="flex gap-3">
          <button type="button" class="btn-plain flex-1" @click="dialog.close()">Cancel</button>
          <button class="btn flex-1" :disabled="!fee || busy">Confirm payment</button>
        </div>
      </form>
    </dialog>
  </div>
</template>
