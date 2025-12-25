<template>
  <div class="rounded-xl border border-gray-200 bg-white shadow-lg">
    <div class="border-b border-gray-100 bg-gradient-to-r from-blue-50 to-white px-6 py-5">
      <div class="flex items-center gap-3">
        <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-600">
          <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
          </svg>
        </div>
        <div>
          <h2 class="text-lg font-bold text-gray-900">맞춤 추천</h2>
          <p class="text-xs text-gray-500">AI 기반 종목 추천</p>
        </div>
      </div>
    </div>

    <div class="p-6">
      <h3 class="mb-6 whitespace-pre-line text-xl font-bold text-gray-900 leading-relaxed">
        {{ rec.title }}
      </h3>

      <div class="relative overflow-hidden rounded-xl border border-gray-200 bg-gradient-to-br from-blue-50 to-white p-6 shadow-sm">
        <div class="flex items-start justify-between mb-6">
          <div>
            <div class="text-2xl font-bold text-gray-900 mb-1">{{ rec.stockName }}</div>
            <div class="inline-flex items-center gap-1 rounded-lg bg-blue-100 px-3 py-1 text-xs font-semibold text-blue-700">
              {{ rec.tag }}
            </div>
          </div>
          
          <div 
            class="flex h-16 w-16 items-center justify-center rounded-full text-xl font-bold text-white shadow-lg"
            :class="getScoreColorClass(rec.score)"
          >
            {{ rec.score }}
          </div>
        </div>

        <button 
          @click="goDetail"
          class="mb-4 w-full rounded-lg bg-gradient-to-r from-blue-600 to-blue-700 py-3 text-sm font-bold text-white shadow-md transition-all hover:from-blue-700 hover:to-blue-800 hover:shadow-lg"
        >
          상세 분석 보기
        </button>

        <div class="rounded-lg border border-gray-200 bg-white/80 p-4">
          <div class="mb-2 flex items-center gap-2">
            <svg class="h-4 w-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <div class="text-xs font-bold text-gray-600">추천 이유</div>
          </div>
          <div class="text-sm font-semibold text-gray-800">
            {{ rec.reason }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { defineProps } from "vue"
import { useRouter } from "vue-router"
import { useStockStore } from "@/stores/stock"

const props = defineProps({
  rec: {
    type: Object,
    required: true,
    // 데이터가 없을 때를 대비한 기본값
    default: () => ({
      title: "데이터 분석 중...",
      stockName: "-",
      stockCode: null,
      tag: "",
      score: 0,
      reason: "잠시만 기다려주세요."
    })
  }
})

const router = useRouter()
const stockStore = useStockStore()

const goDetail = () => {
  if (!props.rec.stockCode) {
    alert('종목 정보가 없습니다.')
    return
  }
  router.push({ name: 'stockDetail', params: { code: props.rec.stockCode } })
}

// 감정 점수에 따른 배지 색상
const getScoreColorClass = (score) => {
  if (score >= 70) return 'bg-gradient-to-br from-red-500 to-red-600' // 긍정: 빨간색
  if (score <= 30) return 'bg-gradient-to-br from-blue-500 to-blue-600' // 부정: 파란색
  return 'bg-gradient-to-br from-gray-400 to-gray-500' // 중립: 회색
}
</script>