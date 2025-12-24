<template>
  <div class="min-h-[calc(100vh-56px)] bg-gradient-to-b from-slate-50 to-white">
    <div class="mx-auto max-w-6xl px-6 py-8">
      <div class="mb-6 flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-semibold tracking-tight text-gray-900">
            {{ stockItem ? stockItem.name : "종목" }}
          </h1>
          <p class="mt-1 text-sm text-gray-500">
            {{ code }}
          </p>
        </div>

        <RouterLink
          :to="{ name: 'home' }"
          class="rounded-md border px-3 py-1.5 text-sm text-gray-700 hover:bg-gray-50"
        >
          홈으로
        </RouterLink>
      </div>

      <div v-if="!stockItem" class="rounded-2xl border bg-white p-6 text-sm text-gray-600 shadow-sm">
        해당 종목을 찾을 수 없습니다.
      </div>

      <div v-else class="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <!-- LEFT (2 cols) -->
        <section class="lg:col-span-2 space-y-6">
          <div class="rounded-2xl border bg-white p-6 shadow-sm">
            <div class="flex items-center justify-between">
              <div class="text-sm text-gray-500">현재가</div>
              <div class="text-xl font-semibold text-gray-900">{{ stock.formatKRW(stockItem.price) }}</div>
            </div>

            <div class="mt-2 flex items-center justify-between">
              <div class="text-sm text-gray-500">등락률</div>
              <div
                class="text-sm font-semibold"
                :class="stockItem.changePct >= 0 ? 'text-emerald-600' : 'text-rose-500'"
              >
                {{ stockItem.changePct >= 0 ? "+" : "" }}{{ stockItem.changePct.toFixed(2) }}%
              </div>
            </div>

            <div class="mt-2 flex items-center justify-between">
              <div class="text-sm text-gray-500">거래량</div>
              <div class="text-sm font-semibold text-gray-900">{{ stock.formatVolume(stockItem.volume) }}</div>
            </div>
          </div>

          <div class="rounded-2xl border bg-white p-6 shadow-sm">
            <div class="text-base font-semibold text-gray-900">요약</div>
            <p class="mt-2 text-sm text-gray-700">
              {{ stockItem.summary }}
            </p>
          </div>

          <StockTrendChart :stock="stockItem" />


        </section>

        <!-- RIGHT (1 col) -->
        <aside class="space-y-6">
          <div class="rounded-2xl border bg-white p-6 shadow-sm">
            <div class="text-base font-semibold text-gray-900">감정 점수</div>
            <div class="mt-3 flex items-center gap-4">
              <div
                class="flex h-16 w-16 items-center justify-center rounded-full bg-blue-600 text-xl font-semibold text-white"
              >
                {{ stockItem.sentiment }}
              </div>
              <div class="text-sm text-gray-600">
                댓글/뉴스 기반의 임시 점수입니다.
              </div>
            </div>
          </div>

          <div class="rounded-2xl border bg-white p-6 shadow-sm">
            <div class="text-base font-semibold text-gray-900">메모</div>
            <textarea
              rows="4"
              class="mt-3 w-full rounded-xl border px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-200"
              placeholder="관찰 포인트를 간단히 기록하세요(목업)"
            ></textarea>
          </div>
        </aside>

        <!-- ✅ TABS (full width, below) -->
        <section class="lg:col-span-3">
          <StockInsightTabs :stock="stockItem" />
        </section>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue"
import { RouterLink, useRoute } from "vue-router"
import { useStockStore } from "@/stores/stock"
import { onMounted, watch } from "vue"

import StockInsightTabs from "@/components/stock/StockInsightTabs.vue"
import StockTrendChart from "@/components/stock/StockTrendChart.vue"


const route = useRoute()
const stock = useStockStore()

const code = computed(() => String(route.params.code || ""))

const stockItem = computed(() => {
  return stock.marketRows.find((r) => r.code === code.value) || null
})

const loadDetailData = () => {
  if (code.value) {
    stock.fetchStockChart(code.value)
    stock.fetchStockYoutube(code.value)
  }
}

onMounted(() => {
  loadDetailData()
})

</script>
