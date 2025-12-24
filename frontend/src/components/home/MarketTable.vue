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
            <th class="px-6 py-3 font-medium">댓글 수</th>
            <th class="px-6 py-3 font-medium">감정 점수</th>
            <th class="px-6 py-3 font-medium">추세</th>
          </tr>
        </thead>

        <tbody class="text-sm">
          <tr
            v-for="row in rows"
            :key="row.code"
            class="cursor-pointer border-b last:border-b-0 hover:bg-slate-50/60"
            @click="goDetail(row.code)"
          >
            <td class="px-6 py-4">
              <div class="font-semibold text-gray-900">{{ row.name }}</div>
              <div class="text-xs text-gray-500">{{ row.code }}</div>
            </td>

            <td class="px-6 py-4 font-semibold text-gray-900">
              {{ formatKrw(row.price) }}
            </td>

            <td class="px-6 py-4">
              <span
                class="font-semibold"
                :class="row.changePct >= 0 ? 'text-emerald-600' : 'text-rose-500'"
              >
                {{ row.changePct >= 0 ? "+" : "" }}{{ Number(row.changePct).toFixed(2) }}%
              </span>
            </td>

            <td class="px-6 py-4 text-gray-700">
              {{ formatCount(row.comments) }}
            </td>

            <td class="px-6 py-4">
              <div class="inline-flex h-10 w-10 items-center justify-center rounded-full bg-blue-600 text-sm font-semibold text-white">
                {{ row.sentiment }}
              </div>
            </td>

            <td class="px-6 py-4">
              <div class="h-10 w-44 rounded-md bg-gradient-to-r from-blue-50 to-blue-100"></div>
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

  const router = useRouter()

  defineProps({
    rows: { type: Array, required: true },
    isLoading: { type: Boolean, default: false },
    formatKrw: { type: Function, required: true },
    formatCount: { type: Function, required: true },
  })

  const goDetail = (code) => {
    router.push({ name: "stockDetail", params: { code } })
  }
</script>
