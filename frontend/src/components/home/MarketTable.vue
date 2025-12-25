<template>
  <div class="rounded-2xl border bg-white shadow-sm">
    <div class="flex items-center justify-between border-b px-6 py-4">
      <h2 class="text-base font-semibold text-gray-900">감정 현황</h2>
      <div class="text-sm text-gray-500">
        {{ isLoading ? "로딩 중..." : `총 ${rows.length}개` }}
      </div>
    </div>

    <div class="overflow-x-auto">
      <table class="w-full text-left">
        <thead class="text-xs text-gray-500">
          <tr class="border-b">
            <th class="px-6 py-3 font-medium">주식명</th>
            <th class="px-6 py-3 font-medium">가격</th>
            <th class="px-6 py-3 font-medium">%변화</th>
            <th class="px-6 py-3 font-medium">거래량</th>
            <th class="px-6 py-3 font-medium text-center">감정 점수</th>
            <th class="px-6 py-3 font-medium">추세</th>
          </tr>
        </thead>

        <tbody class="text-sm">
          <tr
            v-for="row in rows"
            :key="row.code"
            class="cursor-pointer border-b last:border-b-0 hover:bg-slate-50/60 transition-colors"
            @click="goDetail(row.code)"
          >
            <td class="px-6 py-4 whitespace-nowrap">
              <div class="font-semibold text-gray-900">{{ row.name }}</div>
              <div class="text-xs text-gray-500">{{ row.code }}</div>
            </td>

            <td class="px-6 py-4 font-semibold text-gray-900 whitespace-nowrap">
              {{ formatKrw(row.price) }}
            </td>

            <td class="px-6 py-4 whitespace-nowrap">
              <span
                class="font-semibold"
                :class="row.changePct >= 0 ? 'text-red-500' : 'text-blue-500'"
              >
                {{ row.changePct >= 0 ? "+" : "" }}{{ Number(row.changePct).toFixed(2) }}%
              </span>
            </td>

            <td class="px-6 py-4 text-gray-700 whitespace-nowrap">
              {{ formatVolume(row.volume) }}
            </td>

            <td class="px-6 py-4 whitespace-nowrap text-center">
              <div 
                class="inline-flex h-10 w-10 items-center justify-center rounded-full text-xs font-bold text-white shadow-sm"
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

          <tr v-if="!isLoading && rows.length === 0">
            <td colspan="6" class="px-6 py-10 text-center text-sm text-gray-500">
              표시할 데이터가 없습니다.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
  import { useRouter } from "vue-router"
  import MiniChart from "@/components/home/MiniChart.vue"

  const router = useRouter()

  defineProps({
    rows: { type: Array, required: true },
    isLoading: { type: Boolean, default: false },
    formatKrw: { type: Function, required: true },
    formatVolume: { type: Function, required: true },
  })

  const goDetail = (code) => {
    router.push({ name: "stockDetail", params: { code } })
  }

  // [수정됨] 원형 디자인에 맞게 배경색을 진하게(Solid) 변경
  const getScoreColor = (score) => {
    if (score >= 70) return 'bg-red-500'    // 긍정: 빨간 배경
    if (score <= 30) return 'bg-blue-500'   // 부정: 파란 배경
    return 'bg-slate-400'                   // 중립: 회색 배경
  }
</script>