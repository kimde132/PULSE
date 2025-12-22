<template>
  <div class="min-h-[calc(100vh-56px)] bg-gradient-to-b from-slate-50 to-white">
    <div class="mx-auto max-w-6xl px-6 py-8">
      <div class="mb-6">
        <h1 class="text-2xl font-semibold tracking-tight text-gray-900">국내 주식 시장 감정 현황</h1>
        <p class="mt-1 text-sm text-gray-500">목업 데이터 기반 화면 구성 (나중에 API 연결 예정)</p>
      </div>

      <div v-if="stock.error" class="mb-6 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
        데이터를 불러오는 중 오류가 발생했습니다.
      </div>

      <div class="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <section class="lg:col-span-2">
          <MarketTable
            :rows="stock.marketRows"
            :is-loading="stock.isLoading"
            :format-krw="stock.formatKRW"
            :format-count="stock.formatCount"
          />
        </section>

        <aside class="space-y-6">
          <HotStockList
            :items="stock.hotItems"
            :format-count="stock.formatCount"
          />
          <MarketSummary :summary="stock.summary" />
        </aside>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from "vue"
import { useStockStore } from "@/stores/stock"

import MarketTable from "@/components/home/MarketTable.vue"
import HotStockList from "@/components/home/HotStockList.vue"
import MarketSummary from "@/components/home/MarketSummary.vue"

const stock = useStockStore()

onMounted(() => {
  stock.fetchMarketOverview()
})
</script>
