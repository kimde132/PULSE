<template>
  <div class="rounded-xl border border-gray-200 bg-white shadow-lg">
    <div class="border-b border-gray-100 bg-gradient-to-r from-blue-50 to-white px-6 py-5">
      <div class="flex items-center gap-3">
        <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-600">
          <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
        </div>
        <div>
          <h2 class="text-lg font-bold text-gray-900">포트폴리오 가이드</h2>
          <p class="text-xs text-gray-500">투자 인사이트</p>
        </div>
      </div>
    </div>

    <div class="p-6">
      <div class="mb-4">
        <div class="text-xl font-bold text-gray-900">{{ guide.status }}</div>
        <div class="mt-1 text-sm text-gray-500">{{ guide.desc }}</div>
      </div>

      <div v-if="guide.items && guide.items.length > 0" class="mt-5 space-y-3">
        <div
          v-for="(it, i) in guide.items"
          :key="i"
          class="rounded-lg border border-gray-100 bg-gradient-to-br from-gray-50 to-white p-4 shadow-sm transition-all hover:shadow-md"
        >
          <div class="font-bold text-gray-900 mb-1">{{ it.title }}</div>
          <div class="text-sm text-gray-600">{{ it.desc }}</div>
        </div>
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
