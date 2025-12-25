<template>
  <section class="rounded-xl border border-gray-200 bg-white shadow-lg">
    <div class="border-b border-gray-100 bg-gradient-to-r from-blue-50 to-white px-6 py-5">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-orange-500">
            <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          </div>
          <div>
            <h2 class="text-lg font-bold text-gray-900">오늘의 핫 종목</h2>
            <p class="text-xs text-gray-500">거래량 기준</p>
          </div>
        </div>
      </div>
    </div>

    <div class="p-6 space-y-4">
      <article
        v-for="item in items"
        :key="item.code"
        class="group cursor-pointer rounded-xl border border-gray-100 bg-gradient-to-br from-white to-gray-50 p-5 shadow-sm transition-all hover:border-blue-300 hover:shadow-md hover:-translate-y-0.5"
        @click="goDetail(item.code)"
      >
        <div class="flex items-start justify-between gap-4">
          <div class="min-w-0 flex-1">
            <div class="flex items-center gap-2 mb-2">
              <div class="text-xl font-bold text-gray-900 group-hover:text-blue-600 transition-colors">
                {{ item.name }}
              </div>
            </div>
            <div class="mb-3 flex items-center gap-2">
              <span class="inline-flex items-center gap-1 rounded-md bg-blue-50 px-2 py-1 text-xs font-semibold text-blue-700">
                <svg class="h-3 w-3" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M2 11a1 1 0 011-1h2a1 1 0 011 1v5a1 1 0 01-1 1H3a1 1 0 01-1-1v-5zM8 7a1 1 0 011-1h2a1 1 0 011 1v9a1 1 0 01-1 1H9a1 1 0 01-1-1V7zM14 4a1 1 0 011-1h2a1 1 0 011 1v12a1 1 0 01-1 1h-2a1 1 0 01-1-1V4z" />
                </svg>
                거래량 {{ formatVolume(item.volume) }}
              </span>
            </div>
            <p class="line-clamp-2 text-sm font-medium text-gray-600">
              {{ item.summary }}
            </p>
          </div>

          <div class="shrink-0">
            <div 
              class="flex h-14 w-14 items-center justify-center rounded-full text-white font-bold shadow-lg transition-transform group-hover:scale-110"
              :class="getScoreColorClass(item.score)"
            >
              {{ Number(item.score) }}
            </div>
          </div>
        </div>
      </article>

      <div v-if="items.length === 0" class="rounded-xl border border-dashed border-gray-200 bg-gray-50 p-8 text-center">
        <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
        </svg>
        <p class="mt-3 text-sm font-medium text-gray-500">핫 종목이 없습니다.</p>
      </div>
    </div>
  </section>
</template>

<script setup>
  import { useRouter } from "vue-router"

  const router = useRouter()

  defineProps({
    items: { type: Array, required: true },
    formatVolume: { type: Function, required: true },
  })

  const goDetail = (code) => {
    router.push({ name: "stockDetail", params: { code } })
  }

  // 감정 점수에 따른 색상 클래스 반환
  const getScoreColorClass = (score) => {
    const numScore = Number(score)
    if (numScore >= 70) {
      return 'bg-gradient-to-br from-red-500 to-red-600' // 긍정: 빨간색
    }
    if (numScore <= 30) {
      return 'bg-gradient-to-br from-blue-500 to-blue-600' // 부정: 파란색
    }
    return 'bg-gradient-to-br from-gray-400 to-gray-500' // 중립: 회색
  }
</script>
