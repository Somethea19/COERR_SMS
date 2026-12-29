<script setup>
// The boxes for a student. Used by Register and by "Edit details" on the student page,
// so a new box here appears in both. See "Example 2" in GUIDE.md.
import FormField from './FormField.vue'

const form = defineModel({ type: Object, required: true })
defineProps({ errors: { type: Object, default: () => ({}) } })
</script>

<template>
  <FormField label="Full name" :error="errors.full_name">
    <input v-model="form.full_name" class="field" required maxlength="150" autocomplete="off" />
  </FormField>
  <FormField label="Gender (optional)" :error="errors.gender">
    <select v-model="form.gender" class="field">
      <option value="">Not written</option>
      <option value="F">Female</option>
      <option value="M">Male</option>
    </select>
  </FormField>
  <FormField label="Date of birth" :error="errors.date_of_birth">
    <input v-model="form.date_of_birth" type="date" class="field" required />
  </FormField>
  <FormField label="Phone number" hint="The student's, or a parent's." :error="errors.phone">
    <input v-model="form.phone" type="tel" class="field" required maxlength="20" autocomplete="off" />
  </FormField>
</template>
