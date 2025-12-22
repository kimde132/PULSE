<template>
  <section class="rounded-2xl border bg-white p-5 shadow-sm">
    <h2 class="text-base font-semibold text-gray-900">시장 요약</h2>
    <p class="mt-1 text-sm text-gray-500">간단한 요약 리포트(목업)</p>

    <div class="mt-4 rounded-2xl bg-slate-50 p-4">
      <div class="flex items-center justify-between">
        <div class="text-sm font-semibold text-gray-900">시장 요약</div>
        <div class="text-sm font-semibold" :class="changeClass">
          {{ changePrefix }} {{ Number(summary.changePct ?? 0).toFixed(2) }}%
        </div>
      </div>

      <div class="mt-3 h-14 w-full rounded-md bg-white/80"></div>

      <div class="mt-4 grid grid-cols-3 gap-3">
        <div class="rounded-xl bg-white p-3">
          <div class="text-xs text-gray-500">상승</div>
          <div class="mt-1 text-sm font-semibold text-gray-900">{{ summary.up ?? 0 }}</div>
        </div>
        <div class="rounded-xl bg-white p-3">
          <div class="text-xs text-gray-500">하락</div>
          <div class="mt-1 text-sm font-semibold text-gray-900">{{ summary.down ?? 0 }}</div>
        </div>
        <div class="rounded-xl bg-white p-3">
          <div class="text-xs text-gray-500">중립</div>
          <div class="mt-1 text-sm font-semibold text-gray-900">{{ summary.flat ?? 0 }}</div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed } from "vue"

const props = defineProps({
  summary: { type: Object, required: true },
})

const changeValue = computed(() => Number(props.summary.changePct ?? 0))
const changePrefix = computed(() => (changeValue.value >= 0 ? "▲" : "▼"))
const changeClass = computed(() => (changeValue.value >= 0 ? "text-emerald-600" : "text-rose-500"))
</script>
