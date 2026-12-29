<script setup>
// The red error message. It shows nothing when the message is empty.
defineProps({ message: { type: String, default: '' } })
</script>

<template>
  <p v-if="message" role="alert" class="rounded-md border border-wrong/40 bg-wrong/5 px-3 py-2 text-wrong">{{ message }}</p>
</template>
