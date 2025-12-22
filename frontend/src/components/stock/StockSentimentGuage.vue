<template>
  <div class="rounded-2xl border bg-white p-6 shadow-sm">
    <div v-if="!stock" class="text-sm text-gray-500">감정 정보를 불러오는 중...</div>

    <div v-else>
      <!-- Gauge -->
      <div class="flex items-center justify-center">
        <div class="relative h-52 w-full max-w-sm">
          <svg viewBox="0 0 200 120" class="h-full w-full">
            <!-- background arc -->
            <path
              d="M 20 100 A 80 80 0 0 1 180 100"
              fill="none"
              stroke="#E5E7EB"
              stroke-width="18"
              stroke-linecap="round"
            />
            <!-- value arc -->
            <path
              d="M 20 100 A 80 80 0 0 1 180 100"
              fill="none"
              stroke="#2563EB"
              stroke-width="18"
              stroke-linecap="round"
              :stroke-dasharray="dashArray"
              :stroke-dashoffset="dashOffset"
            />
          </svg>

          <!-- Center text -->
          <div class="absolute inset-0 flex flex-col items-center justify-end pb-6">
            <div class="text-5xl font-bold text-blue-600">{{ score }}</div>
            <div class="mt-1 text-xl font-semibold text-blue-600">{{ label }}</div>
          </div>
        </div>
      </div>

      <div class="mt-4 h-px w-full bg-gray-100" />

      <!-- Trust box -->
      <div class="mt-4 rounded-2xl bg-slate-50 p-4">
        <div class="flex items-center gap-3">
          <div class="flex h-10 w-10 items-center justify-center rounded-full bg-white shadow-sm">
            <span class="text-lg">✅</span>
          </div>
          <div>
            <div class="text-sm font-semibold text-gray-900">AI 분석 신뢰도</div>
            <div class="mt-1 text-sm text-gray-600">
              스팸 95% 필터링, 긍정 확률 {{ positiveProb }}%
            </div>
          </div>
        </div>
      </div>

      <!-- Optional info -->
      <div class="mt-3 text-xs text-gray-400">
        * 감정 점수는 댓글/뉴스 기반 목업 지표입니다.
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue"

const props = defineProps({
  stock: { type: Object, default: null },
})

const score = computed(() => {
  const s = Number(props.stock?.sentiment ?? 0)
  return Math.max(0, Math.min(100, s))
})

const label = computed(() => {
  const s = score.value
  if (s >= 85) return "매우 긍정"
  if (s >= 70) return "긍정"
  if (s >= 50) return "중립"
  if (s >= 30) return "부정"
  return "매우 부정"
})

const positiveProb = computed(() => {
  // 목업: 점수 기반으로 “긍정 확률”을 대충 맵핑
  return Math.max(0, Math.min(99, Math.round(score.value * 0.95)))
})

// SVG arc 계산 (반원 길이 대략치)
// path 길이를 정확히 재지 않고도, 목업으로 충분히 자연스럽게 보이게 설정
const dashArray = 260
const dashOffset = computed(() => {
  const ratio = score.value / 100 // 0~1
  return dashArray * (1 - ratio)
})
</script>
