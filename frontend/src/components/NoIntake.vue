<!-- Shown on pages that need an intake when there is none yet. -->
<template>
  <div class="panel p-6">
    <h2>There is no intake yet</h2>
    <p class="mt-1 mb-4 text-quiet">An intake holds the registration, test and payment dates for six months.</p>
    <RouterLink :to="{ name: 'intakes' }" class="btn">Create the first intake</RouterLink>
  </div>
</template>
