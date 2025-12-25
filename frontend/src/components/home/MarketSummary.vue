<template>
  <section class="rounded-xl border border-gray-200 bg-white shadow-lg">
    <div class="border-b border-gray-100 bg-gradient-to-r from-blue-50 to-white px-6 py-5">
      <div class="flex items-center gap-3">
        <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-600">
          <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
        </div>
        <div>
          <h2 class="text-lg font-bold text-gray-900">시장 요약</h2>
          <p class="text-xs text-gray-500">전체 시장 현황</p>
        </div>
      </div>
    </div>

    <div class="p-6">
      <div class="rounded-xl bg-gradient-to-br from-blue-50 to-white p-6 shadow-sm">
        <!-- 마켓 전체 온도 -->
        <div class="mb-6">
          <div class="text-sm font-semibold text-gray-600 mb-3">마켓 전체 온도</div>
          <div class="relative w-full h-32 flex items-center justify-center">
            <!-- 온도계 배경 -->
            <svg viewBox="0 0 200 100" class="w-full h-full overflow-visible">
              <!-- 배경 아크 -->
              <path 
                d="M 20 100 A 80 80 0 0 1 180 100" 
                fill="none" 
                stroke="#e5e7eb" 
                stroke-width="20" 
                stroke-linecap="round" 
              />
              <!-- 온도 아크 -->
              <path 
                d="M 20 100 A 80 80 0 0 1 180 100" 
                fill="none" 
                :stroke="getTemperatureColor(summary.marketTemperature)" 
                stroke-width="20" 
                stroke-linecap="round"
                class="transition-all duration-1000 ease-out"
                :style="{ strokeDasharray: `${(summary.marketTemperature / 100) * 251} 251` }"
              />
            </svg>
            <!-- 온도 숫자 -->
            <div class="absolute bottom-0 mb-[-10px] flex flex-col items-center">
              <span class="text-4xl font-black tracking-tighter" :class="getTemperatureTextColor(summary.marketTemperature)">
                {{ summary.marketTemperature }}
              </span>
              <span class="text-xs font-semibold mt-1" :class="getTemperatureTextColor(summary.marketTemperature)">
                {{ getTemperatureLabel(summary.marketTemperature) }}
              </span>
            </div>
          </div>
        </div>

        <!-- 시장 변화율 -->
        <div class="flex items-center justify-between mb-4">
          <div class="text-sm font-semibold text-gray-600">7일 전 대비</div>
          <div class="flex items-center gap-2 rounded-lg px-3 py-1.5" :class="changeClass.includes('emerald') ? 'bg-emerald-50' : 'bg-rose-50'">
            <span class="text-lg font-bold" :class="changeClass">
              {{ changePrefix }} {{ Math.abs(Number(summary.changePct ?? 0)).toFixed(2) }}%
            </span>
          </div>
        </div>

        <div class="grid grid-cols-3 gap-3">
          <div class="rounded-lg bg-white p-4 shadow-sm border border-gray-100">
            <div class="text-xs font-semibold text-gray-500 mb-2">상승</div>
            <div class="text-2xl font-bold text-emerald-600">{{ summary.up ?? 0 }}</div>
            <div class="mt-1 text-xs text-gray-400">종목</div>
          </div>
          <div class="rounded-lg bg-white p-4 shadow-sm border border-gray-100">
            <div class="text-xs font-semibold text-gray-500 mb-2">하락</div>
            <div class="text-2xl font-bold text-rose-600">{{ summary.down ?? 0 }}</div>
            <div class="mt-1 text-xs text-gray-400">종목</div>
          </div>
          <div class="rounded-lg bg-white p-4 shadow-sm border border-gray-100">
            <div class="text-xs font-semibold text-gray-500 mb-2">중립</div>
            <div class="text-2xl font-bold text-gray-600">{{ summary.flat ?? 0 }}</div>
            <div class="mt-1 text-xs text-gray-400">종목</div>
          </div>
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

// 마켓 온도 관련 함수들
const getTemperatureColor = (temp) => {
  if (temp >= 70) return '#ef4444' // Red-500 (긍정)
  if (temp <= 30) return '#3b82f6' // Blue-500 (부정)
  return '#9ca3af' // Gray-400 (중립)
}

const getTemperatureTextColor = (temp) => {
  if (temp >= 70) return 'text-red-600'
  if (temp <= 30) return 'text-blue-600'
  return 'text-gray-600'
}

const getTemperatureLabel = (temp) => {
  if (temp >= 70) return '매우 긍정'
  if (temp <= 30) return '매우 부정'
  return '중립'
}
</script>
