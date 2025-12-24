<template>
  <div class="rounded-2xl bg-white shadow-sm ring-1 ring-slate-200 p-6">
    <div class="text-2xl font-extrabold text-slate-900">{{ guide.title }}</div>
    <div class="mt-1 text-slate-500">{{ guide.subtitle }}</div>

    <div class="mt-5 space-y-3">
      <div
        v-for="(it, i) in guide.items"
        :key="i"
        class="rounded-xl bg-slate-50 ring-1 ring-slate-200 p-4"
      >
        <div class="font-bold text-slate-900">{{ it.title }}</div>
        <div class="text-sm text-slate-600 mt-1">{{ it.desc }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
  import { defineProps } from 'vue'
  
  defineProps({
    guide: { type: Object, required: true },
  })
</script>
