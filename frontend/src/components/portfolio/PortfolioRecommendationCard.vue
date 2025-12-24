<template>
  <div class="rounded-2xl bg-white shadow-sm ring-1 ring-slate-200 p-6">
    <div class="text-lg font-semibold text-slate-900 mb-3">맞춤 추천</div>

    <div class="rounded-2xl bg-slate-50 ring-1 ring-slate-200 p-6">
      <div class="whitespace-pre-line text-3xl font-extrabold leading-tight text-slate-900">
        <span v-for="(part, idx) in headerParts" :key="idx">
          <span v-if="part.isHighlight" class="text-blue-700">{{ part.text }}</span>
          <span v-else>{{ part.text }}</span>
        </span>
      </div>

      <div class="mt-6 flex items-start justify-between gap-4">
        <div>
          <div class="text-3xl font-bold text-slate-900">{{ rec.stockName }}</div>
          <div class="text-sm text-slate-500">오늘 핫 종목</div>
        </div>

        <div class="h-16 w-16 rounded-full bg-blue-700 text-white flex items-center justify-center text-2xl font-bold shadow">
          {{ rec.badgeScore }}
        </div>
      </div>

      <button class="mt-5 w-full rounded-xl bg-blue-700 py-4 text-white text-lg font-semibold hover:bg-blue-800 transition">
        {{ rec.cta }}
      </button>

      <div class="mt-4 rounded-xl bg-white/70 ring-1 ring-slate-200 p-4">
        <div class="text-sm font-semibold text-slate-500">{{ rec.reasonTitle }}</div>
        <div class="mt-1 text-lg font-bold text-slate-900">{{ rec.reasonText }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { defineProps, computed } from "vue"

const props = defineProps({
  rec: { type: Object, required: true },
})

// "기아"만 파란색 강조하고 싶어서 텍스트를 쪼개는 간단 처리
const headerParts = computed(() => {
  const h = props.rec.header || ""
  const key = props.rec.stockName || ""
  const idx = h.indexOf(key)
  if (idx === -1 || !key) return [{ text: h, isHighlight: false }]

  return [
    { text: h.slice(0, idx), isHighlight: false },
    { text: key, isHighlight: true },
    { text: h.slice(idx + key.length), isHighlight: false },
  ]
})
</script>
