<!-- <script setup>

</script>

<template>

</template>

<style scoped>

</style> -->

<template>
  <div class="min-h-screen bg-gradient-to-b from-slate-50 to-slate-100">
    <Navbar />
    <main class="mx-auto max-w-6xl px-6 py-10">
      <RouterView />
    </main>
  </div>
</template>

<script setup>
import Navbar from "./components/Navbar.vue";
</script>
