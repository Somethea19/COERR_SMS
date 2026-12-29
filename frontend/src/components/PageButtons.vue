<script setup>
// Previous and Next buttons for long lists.
defineProps({ list: { type: Object, required: true } })
</script>

<template>
  <div v-if="list.next || list.page > 1" class="mt-4 flex items-center gap-3">
    <button class="btn-plain" :disabled="list.page === 1" @click="list.go(list.page - 1)">Previous</button>
    <span class="text-quiet">Page {{ list.page }}</span>
    <button class="btn-plain" :disabled="!list.next" @click="list.go(list.page + 1)">Next</button>
  </div>
</template>
