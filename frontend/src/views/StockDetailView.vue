<template>
  <div class="min-h-[calc(100vh-56px)] bg-gradient-to-br from-blue-50 via-white to-blue-50">
    <div class="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      
      <div class="mb-8 flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold tracking-tight text-gray-900 flex items-center gap-3">
            {{ stockItem ? stockItem.name : "로딩 중..." }}
            <span v-if="stockItem" class="text-sm font-semibold text-blue-600 bg-blue-50 px-3 py-1 rounded-full border border-blue-200">
              {{ stockItem.industry }}
            </span>
          </h1>
          <p class="mt-2 text-sm font-medium text-gray-600">
            {{ code }}
          </p>
        </div>

        <button
          @click="goHome"
          class="rounded-lg bg-white border border-gray-200 px-4 py-2 text-sm font-semibold text-gray-700 hover:bg-gray-50 transition shadow-sm"
        >
          홈으로
        </button>
      </div>

      <div v-if="!stockItem" class="rounded-xl border border-gray-200 bg-white p-12 text-center text-gray-500 shadow-sm">
        <p>종목 정보를 불러오는 중입니다...</p>
      </div>

      <div v-else class="grid grid-cols-1 gap-6 lg:grid-cols-3 mb-8">
        
        <section class="lg:col-span-2 space-y-6">
          <div class="rounded-xl border border-gray-200 bg-white p-6 shadow-sm flex items-center justify-between">
            <div>
              <div class="text-sm font-semibold text-gray-600 mb-1">현재가</div>
              <div class="text-4xl font-bold text-gray-900">
                {{ stockStore.formatKRW(stockItem.price) }}
              </div>
            </div>
            
            <div class="flex gap-8">
              <div class="text-right">
                <div class="text-sm font-semibold text-gray-600 mb-1">등락률</div>
                <div
                  class="text-xl font-bold"
                  :class="stockItem.changePct >= 0 ? 'text-red-600' : 'text-blue-600'"
                >
                  {{ stockItem.changePct >= 0 ? "▲" : "▼" }} {{ Math.abs(stockItem.changePct).toFixed(2) }}%
                </div>
              </div>
              <div class="text-right hidden sm:block">
                <div class="text-sm font-semibold text-gray-600 mb-1">거래량</div>
                <div class="text-lg font-bold text-gray-900">
                  {{ stockStore.formatVolume(stockItem.volume) }}
                </div>
              </div>
            </div>
          </div>

          <StockTrendChart :stock="stockItem" />
        </section>

        <aside class="space-y-6">
          
          <div class="rounded-xl border border-gray-200 bg-white p-6 shadow-sm h-[320px] flex flex-col items-center justify-center text-center relative overflow-hidden">
            <div class="text-base font-bold text-gray-900 mb-2 z-10">AI 시장 감정 점수</div>
            
            <div class="relative w-64 h-32 mt-4 z-10 flex justify-center items-end">
              <svg viewBox="0 0 200 100" class="w-full h-full overflow-visible">
                <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="#e5e7eb" stroke-width="24" stroke-linecap="round" />
                
                <path 
                  d="M 20 100 A 80 80 0 0 1 180 100" 
                  fill="none" 
                  :stroke="getScoreColorHex(stockItem.sentiment_score)" 
                  stroke-width="24" 
                  stroke-linecap="round"
                  class="transition-all duration-1000 ease-out"
                  :style="{ strokeDasharray: `${(stockItem.sentiment_score / 100) * 251} 251` }"
                />
              </svg>

              <div class="absolute bottom-0 mb-[-10px] flex flex-col items-center">
                <span class="text-5xl font-black text-gray-900 tracking-tighter">
                  {{ stockItem.sentiment_score }}
                </span>
              </div>
            </div>

            <div class="mt-4 z-10">
              <span class="text-xl font-bold" :class="getScoreText(stockItem.sentiment_score)">
                {{ getScoreLabel(stockItem.sentiment_score) }}
              </span>
              <p class="text-xs text-gray-500 mt-1">뉴스/커뮤니티/유튜브 종합 분석</p>
            </div>

            <div 
              class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-48 h-48 bg-opacity-20 rounded-full blur-3xl -z-0"
              :class="getScoreBgBlur(stockItem.sentiment_score)"
            ></div>
          </div>

        </aside>
      </div>

      <section v-if="stockItem">
        <StockInsightTabs :stock="stockItem" />
      </section>

    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from "vue"
import { useRoute, useRouter } from "vue-router"
import { useStockStore } from "@/stores/stock"
import StockTrendChart from "@/components/stock/StockTrendChart.vue"
import StockInsightTabs from "@/components/stock/StockInsightTabs.vue" 

const route = useRoute()
const router = useRouter()
const stockStore = useStockStore()
const code = computed(() => String(route.params.code || ""))

const goHome = () => {
  router.push({ name: 'home' })
}

const stockItem = computed(() => {
  return stockStore.marketRows.find((r) => r.code === code.value) || null
})

onMounted(async () => {
  if (stockStore.marketRows.length === 0) {
    await stockStore.fetchMarketOverview()
  }
  if (code.value) {
    stockStore.fetchStockChart(code.value)
    stockStore.fetchStockYoutube(code.value)
    stockStore.fetchStockNews(code.value)
    stockStore.fetchStockComments(code.value)
  }
})

// --- Helpers (감정 점수 스타일) ---

// 1. 아크 색상 코드 (SVG Stroke용)
const getScoreColorHex = (score) => {
  if (score >= 70) return '#ef4444' // Red-500
  if (score <= 30) return '#3b82f6' // Blue-500
  return '#9ca3af' // Gray-400
}

// 2. 텍스트 색상 클래스
const getScoreText = (score) => {
  if (score >= 70) return 'text-red-600'
  if (score <= 30) return 'text-blue-600'
  return 'text-gray-600'
}

// 3. 상태 라벨
const getScoreLabel = (score) => {
  if (score >= 70) return '매우 긍정'
  if (score <= 30) return '매우 부정'
  return '중립'
}

// 4. 배경 블러 효과
const getScoreBgBlur = (score) => {
  if (score >= 70) return 'bg-red-500'
  if (score <= 30) return 'bg-blue-500'
  return 'bg-gray-400'
}
</script>