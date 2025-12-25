<template>
  <div class="rounded-xl border border-gray-200 bg-white shadow-lg">
    <div class="flex items-center justify-between border-b border-gray-100 bg-gradient-to-r from-blue-50 to-white px-6 py-5">
      <div class="flex items-center gap-3">
        <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-600">
          <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
        </div>
        <div>
          <h2 class="text-lg font-bold text-gray-900">시장 감정 현황</h2>
          <p class="text-xs text-gray-500">종목별 감정 점수</p>
        </div>
      </div>
      <div class="rounded-lg bg-white px-4 py-2 shadow-sm">
        <span class="text-sm font-semibold text-gray-700">
          {{ isLoading ? "로딩 중..." : `총 ${rows.length}개 (${displayedRows.length}개 표시)` }}
        </span>
      </div>
    </div>

    <div class="overflow-x-auto">
      <table class="w-full text-left">
        <thead class="bg-gray-50 text-xs font-semibold text-gray-600">
          <tr class="border-b border-gray-100">
            <th class="px-6 py-4 font-semibold">주식명</th>
            <th class="px-6 py-4 font-semibold">가격</th>
            <th class="px-6 py-4 font-semibold">%변화</th>
            <th class="px-6 py-4 font-semibold">거래량</th>
            <th class="px-6 py-4 font-semibold text-center">감정 점수</th>
            <th class="px-6 py-4 font-semibold">추세</th>
          </tr>
        </thead>

        <tbody class="text-sm">
          <tr
            v-for="row in displayedRows"
            :key="row.code"
            class="cursor-pointer border-b border-gray-50 last:border-b-0 transition-all hover:bg-blue-50/50 hover:shadow-sm"
            @click="goDetail(row.code)"
          >
            <td class="px-6 py-4 whitespace-nowrap">
              <div class="font-bold text-gray-900">{{ row.name }}</div>
              <div class="text-xs font-medium text-gray-400">{{ row.code }}</div>
            </td>

            <td class="px-6 py-4 font-bold text-gray-900 whitespace-nowrap">
              {{ formatKrw(row.price) }}
            </td>

            <td class="px-6 py-4 whitespace-nowrap">
              <span
                class="inline-flex items-center gap-1 rounded-lg px-2 py-1 font-bold"
                :class="row.changePct >= 0 ? 'bg-red-50 text-red-600' : 'bg-blue-50 text-blue-600'"
              >
                <svg v-if="row.changePct >= 0" class="h-3 w-3" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M5.293 9.707a1 1 0 010-1.414l4-4a1 1 0 011.414 0l4 4a1 1 0 01-1.414 1.414L11 7.414V15a1 1 0 11-2 0V7.414L6.707 9.707a1 1 0 01-1.414 0z" clip-rule="evenodd" />
                </svg>
                <svg v-else class="h-3 w-3" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M14.707 10.293a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 111.414-1.414L9 12.586V5a1 1 0 012 0v7.586l2.293-2.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                </svg>
                {{ row.changePct >= 0 ? "+" : "" }}{{ Number(row.changePct).toFixed(2) }}%
              </span>
            </td>

            <td class="px-6 py-4 font-medium text-gray-700 whitespace-nowrap">
              {{ formatVolume(row.volume) }}
            </td>

            <td class="px-6 py-4 whitespace-nowrap text-center">
              <div 
                class="inline-flex h-12 w-12 items-center justify-center rounded-full text-sm font-bold text-white shadow-md transition-transform hover:scale-110"
                :class="getScoreColor(row.sentiment_score)"
              >
                {{ row.sentiment_score }}
              </div>
            </td>

            <td class="px-3 py-4 whitespace-nowrap">
              <MiniChart 
                v-if="row.trend && row.trend.length > 0"
                :data="row.trend" 
                :is-up="row.changePct >= 0"
              />
              <div v-else class="h-10 w-24 rounded-md bg-slate-50 flex items-center justify-center text-xs text-slate-300">
                NO DATA
              </div>
            </td>
          </tr>

          <tr v-if="!isLoading && displayedRows.length === 0">
            <td colspan="6" class="px-6 py-10 text-center text-sm text-gray-500">
              표시할 데이터가 없습니다.
            </td>
          </tr>
        </tbody>
      </table>

      <!-- 무한 스크롤 로딩 영역 -->
      <div 
        v-if="hasMoreRows && !isLoading"
        ref="loadMoreTrigger"
        class="flex items-center justify-center py-6"
      >
        <button
          @click="loadMore"
          class="inline-flex items-center gap-2 rounded-lg bg-blue-50 px-4 py-2 text-sm font-semibold text-blue-600 hover:bg-blue-100 transition-colors"
        >
          <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
          </svg>
          더 보기
        </button>
      </div>

      <div v-if="!hasMoreRows && displayedRows.length > 0" class="py-4 text-center text-xs text-gray-400">
        모든 데이터를 불러왔습니다.
      </div>
    </div>
  </div>
</template>

<script setup>
  import { ref, computed, onMounted, onUnmounted } from "vue"
  import { useRouter } from "vue-router"
  import { useStockStore } from "@/stores/stock"
  import MiniChart from "@/components/home/MiniChart.vue"

  const router = useRouter()
  const stockStore = useStockStore()
  const loadMoreTrigger = ref(null)

  const props = defineProps({
    rows: { type: Array, required: true },
    isLoading: { type: Boolean, default: false },
    formatKrw: { type: Function, required: true },
    formatVolume: { type: Function, required: true },
  })

  const displayedRows = computed(() => stockStore.displayedRows)
  const hasMoreRows = computed(() => stockStore.hasMoreRows)

  const goDetail = (code) => {
    router.push({ name: "stockDetail", params: { code } })
  }

  const loadMore = () => {
    stockStore.loadMoreRows()
  }

  // 스크롤 감지로 자동 로드
  const handleScroll = () => {
    if (!loadMoreTrigger.value || !hasMoreRows.value || props.isLoading) return

    const rect = loadMoreTrigger.value.getBoundingClientRect()
    const isVisible = rect.top <= window.innerHeight + 200 // 200px 여유

    if (isVisible) {
      loadMore()
    }
  }

  onMounted(() => {
    window.addEventListener('scroll', handleScroll)
  })

  onUnmounted(() => {
    window.removeEventListener('scroll', handleScroll)
  })

  // [수정됨] 원형 디자인에 맞게 배경색을 진하게(Solid) 변경
  const getScoreColor = (score) => {
    if (score >= 70) return 'bg-red-500'    // 긍정: 빨간 배경
    if (score <= 30) return 'bg-blue-500'   // 부정: 파란 배경
    return 'bg-slate-400'                   // 중립: 회색 배경
  }
</script>