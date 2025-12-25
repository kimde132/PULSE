<template>
  <div class="rounded-2xl border bg-white p-6 shadow-sm">
    <div class="mb-4 text-sm font-bold text-slate-800">맞춤 추천</div>

    <h3 class="mb-6 whitespace-pre-line text-lg font-extrabold text-slate-900 leading-snug">
      {{ rec.title }}
    </h3>

    <div class="relative overflow-hidden rounded-xl border border-slate-100 bg-slate-50 p-5">
      <div class="flex items-start justify-between">
        <div>
          <div class="text-xl font-bold text-slate-900">{{ rec.stockName }}</div>
          <div class="mt-1 text-xs font-medium text-slate-500">{{ rec.tag }}</div>
        </div>
        
        <div class="flex h-12 w-12 items-center justify-center rounded-full bg-blue-600 text-lg font-bold text-white shadow-md">
          {{ rec.score }}
        </div>
      </div>

      <button class="mt-4 w-full rounded-lg bg-blue-600 py-3 text-sm font-bold text-white transition hover:bg-blue-700">
        적용 보기
      </button>

      <div class="mt-4 rounded-lg bg-slate-200/50 p-3">
        <div class="text-xs font-bold text-slate-500 mb-1">이유</div>
        <div class="text-sm font-bold text-slate-800">
          {{ rec.reason }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { defineProps } from "vue"

defineProps({
  rec: {
    type: Object,
    required: true,
    // 데이터가 없을 때를 대비한 기본값
    default: () => ({
      title: "데이터 분석 중...",
      stockName: "-",
      tag: "",
      score: 0,
      reason: "잠시만 기다려주세요."
    })
  }
})
</script>