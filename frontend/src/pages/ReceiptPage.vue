<script setup>
// RECEIPT: the page that is printed. Change the text or the order of the lines here.
// Classes that start with "print:" are used only on paper.
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api'
import ErrorNote from '../components/ErrorNote.vue'
import { classTime, day, money } from '../format'
import { useSchool } from '../stores/school'

const school = useSchool()
const route = useRoute()
const item = ref(null)
const schoolClass = ref(null)
const error = ref('')
const cash = (amount) => money(amount, school.currency)
const print = () => window.print()

onMounted(async () => {
  try {
    const [enrollment] = await Promise.all([api(`enrollments/${route.params.id}`), school.load()])
    if (!enrollment.payment) return (error.value = 'This student has not paid yet, so there is no receipt.')
    if (enrollment.school_class) schoolClass.value = await api(`classes/${enrollment.school_class}`)
    item.value = enrollment
  } catch (e) {
    error.value = e.message
  }
})

// The lines on the receipt. Each one is [text, value].
const lines = computed(() => item.value && [
  ['Student number', item.value.student.code],
  ['Name', item.value.student.full_name],
  ['Phone', item.value.student.phone],
  ['Student', item.value.kind === 'new' ? 'New' : 'Old'],
  ['Level', school.levelName(item.value.level)],
  ...(schoolClass.value ? [['Class', classTime(schoolClass.value)]] : []),
])
</script>

<template>
  <main class="mx-auto max-w-md p-6 print:max-w-none print:p-0">
    <ErrorNote :message="error" />
    <template v-if="item">
      <button class="btn mb-6 w-full print:hidden" @click="print">Print</button>
      <article class="border border-line bg-white p-6 print:border-0 print:p-0">
        <!-- The top of the receipt, for example COERR ( C1 ). -->
        <h1 class="text-center">COERR ( {{ school.buildingName(item.building) }} )</h1>
        <p class="text-center">Receipt</p>
        <div class="mt-4 flex justify-between border-b border-ink pb-2 tabular-nums">
          <span>No. {{ item.payment.receipt_no }}</span><span>{{ day(item.payment.paid_at) }}</span>
        </div>
        <dl class="mt-3 space-y-1">
          <div v-for="[label, value] in lines" :key="label" class="flex justify-between gap-4"><dt>{{ label }}</dt><dd class="text-right font-medium">{{ value }}</dd></div>
        </dl>
        <dl class="mt-3 space-y-1 border-t border-ink pt-3 tabular-nums">
          <div class="flex justify-between"><dt>School fee</dt><dd>{{ cash(item.payment.tuition) }}</dd></div>
          <div class="flex justify-between"><dt>Book</dt><dd>{{ cash(item.payment.book) }}</dd></div>
          <div class="flex justify-between text-lg font-semibold"><dt>Total paid</dt><dd>{{ cash(item.payment.total) }}</dd></div>
        </dl>
        <p class="mt-6">Received by: {{ item.payment.received_by }}</p>
      </article>
    </template>
  </main>
</template>
