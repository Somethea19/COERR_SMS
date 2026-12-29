// FORMAT: how dates, times, money and student steps are shown. Change the text here and every page follows.

export function day(iso) {
  if (!iso) return 'Not set yet'
  const [y, m, d] = iso.slice(0, 10).split('-').map(Number)
  return new Date(y, m - 1, d).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' })
}

/** '13:30:00' becomes '1:30 PM' */
export function clock(value) {
  const [h, m] = value.split(':')
  return `${h % 12 || 12}:${m} ${h < 12 ? 'AM' : 'PM'}`
}

export const dayNames = { weekday: 'Mon-Fri', weekend: 'Sat-Sun' }

export const classTime = (c) => `${dayNames[c.days]}, ${clock(c.start_time)} to ${clock(c.end_time)}`

export const money = (amount, currency) =>
  new Intl.NumberFormat('en', { style: 'currency', currency }).format(Number(amount))

// School fee + book. Django compares this with its own total before it saves a payment.
export const feeTotal = (fee) => (Number(fee.tuition) + Number(fee.book)).toFixed(2)

export const stages = {
  waiting_test: 'Waiting for test result',
  waiting_payment: 'Waiting for payment',
  enrolled: 'Enrolled',
}

/** What staff do next for a student: [status, button label, page to open]. */
export function nextStep({ id, code, kind, stage, school_class }) {
  const query = { search: code }
  return {
    not_registered: ['Not registered in this intake', 'Register again', { name: 'register', query: { student: id } }],
    waiting_test: [stages.waiting_test, 'Enter test result', { name: 'test-results', query }],
    returning: ['Old student, not back yet', 'Take payment', { name: 'payments', query: { kind, ...query } }],
    waiting_payment: [stages.waiting_payment, 'Take payment', { name: 'payments', query: { kind, ...query } }],
    enrolled: school_class
      ? [stages.enrolled, null, null]
      : ['Paid, no class yet', 'Choose class', { name: 'student', params: { id } }],
  }[stage]
}
