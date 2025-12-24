<template>
  <div class="rounded-2xl border bg-white p-6 shadow-sm">
    <div v-if="!stock" class="text-sm text-gray-500">종목 정보를 불러오는 중...</div>

    <div v-else>
      <div class="text-2xl font-semibold text-gray-900">{{ stock.name }}</div>
      <div class="mt-1 text-sm text-gray-500">{{ stock.code }}</div>

      <div class="mt-4 flex items-end gap-3">
        <div class="text-3xl font-bold tracking-tight text-gray-900">
          {{ formatKRW(stock.price) }}
        </div>

        <div
          class="pb-1 text-lg font-semibold"
          :class="stock.changePct >= 0 ? 'text-emerald-600' : 'text-rose-500'"
        >
          {{ stock.changePct >= 0 ? "+" : "" }}{{ Number(stock.changePct).toFixed(2) }}%
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  stock: { type: Object, default: null },
})

const formatKRW = (n) => `${Number(n).toLocaleString("ko-KR")}원`
</script>
