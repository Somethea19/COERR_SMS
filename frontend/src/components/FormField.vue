<script setup>
// One box in a form: label, hint, and the red error message under it.
defineProps({ label: String, hint: String, error: String })
</script>

<template>
  <label class="block">
    <span class="label">{{ label }}</span>
    <slot />
    <span v-if="error" role="alert" class="mt-1 block text-sm text-wrong">{{ error }}</span>
    <span v-else-if="hint" class="mt-1 block text-sm text-quiet">{{ hint }}</span>
  </label>
</template>
