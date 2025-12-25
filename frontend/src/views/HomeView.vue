<template>
  <div class="min-h-[calc(100vh-56px)] bg-gradient-to-br from-blue-50 via-white to-blue-50">
    <div class="mx-auto max-w-screen-2xl px-6 py-8">
      <!-- Header Section -->
      <div class="mb-8">
        <div class="flex items-center justify-between">
          <div>
            <h1 class="text-3xl font-bold tracking-tight text-gray-900">
              국내 주식 시장 <span class="text-blue-600">감정 현황</span>
            </h1>
            <p class="mt-2 text-sm text-gray-600">
              시장 감정 분석으로 투자 인사이트를 확인하세요
            </p>
          </div>
          <div class="hidden items-center gap-2 rounded-lg bg-white px-4 py-2 shadow-sm md:flex">
            <svg class="h-5 w-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            <span class="text-sm font-semibold text-gray-700">자동 업데이트</span>
          </div>
        </div>
      </div>

      <!-- Error Message -->
      <div v-if="stock.error" class="mb-6 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700 shadow-sm">
        <div class="flex items-center gap-2">
          <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          데이터를 불러오는 중 오류가 발생했습니다.
        </div>
      </div>

      <!-- Main Content Grid -->
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <!-- Market Table Section -->
        <section class="lg:col-span-2">
          <MarketTable
            :rows="stock.marketRows"
            :is-loading="stock.isLoading"
            :format-krw="stock.formatKRW"
            :format-volume="stock.formatVolume"
          />
        </section>

        <!-- Sidebar -->
        <aside class="space-y-6">
          <HotStockList
            :items="stock.hotItems"
            :format-volume="stock.formatVolume"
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
