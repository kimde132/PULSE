<template>
  <div class="rounded-2xl bg-white shadow-sm ring-1 ring-slate-200 p-6">
    <div class="flex items-center gap-4">
      <div class="h-14 w-14 rounded-full bg-slate-500 text-white flex items-center justify-center text-xl font-semibold">
        {{ user.avatarLetter }}
      </div>
      <div>
        <div class="text-xl font-bold text-slate-900">{{ user.name }}</div>
        <div class="text-sm text-slate-500">{{ user.subtitle }}</div>
      </div>
    </div>

    <div class="my-6 h-px bg-slate-200"></div>

    <div class="text-sm text-slate-600">총 자산가격</div>
    <div class="mt-1 text-4xl font-extrabold tracking-tight text-slate-900">
      {{ totalAssetText }}
    </div>

    <slot />
  </div>
</template>

<script setup>
  import { defineProps } from 'vue'

  defineProps({
    user: { type: Object, required: true },
    totalAssetText: { type: String, required: true },
  })
</script>
