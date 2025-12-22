<template>
  <div v-if="!stock" class="text-sm text-gray-500">
    종목 정보를 불러오는 중...
  </div>

  <div v-else class="space-y-4">
    <div class="text-base font-semibold text-gray-900">핵심 요약</div>

    <div class="rounded-2xl bg-slate-50 p-4 text-sm text-gray-700">
      {{ stock.summary || "요약 데이터가 아직 없습니다(목업)." }}
    </div>

    <div class="grid grid-cols-1 gap-4 md:grid-cols-3">
      <div class="rounded-2xl border p-4">
        <div class="text-xs text-gray-500">감정 점수</div>
        <div class="mt-2 text-lg font-semibold text-gray-900">{{ stock.sentiment }}</div>
      </div>

      <div class="rounded-2xl border p-4">
        <div class="text-xs text-gray-500">댓글 수</div>
        <div class="mt-2 text-lg font-semibold text-gray-900">{{ formatCount(stock.comments) }}</div>
      </div>

      <div class="rounded-2xl border p-4">
        <div class="text-xs text-gray-500">등락률</div>
        <div
          class="mt-2 text-lg font-semibold"
          :class="stock.changePct >= 0 ? 'text-emerald-600' : 'text-rose-500'"
        >
          {{ stock.changePct >= 0 ? "+" : "" }}{{ Number(stock.changePct).toFixed(2) }}%
        </div>
      </div>
    </div>

    <div class="rounded-2xl border p-4">
      <div class="text-sm font-semibold text-gray-900">관찰 포인트</div>
      <ul class="mt-2 list-disc space-y-1 pl-5 text-sm text-gray-700">
        <li>댓글 증가가 “일시 이벤트”인지 “추세 전환”인지 분리 필요</li>
        <li>부정/긍정 키워드 상위 항목(뉴스/커뮤니티) 비교</li>
        <li>가격 변동과 감정 점수의 선행/후행 관계 확인</li>
      </ul>
    </div>
  </div>
</template>

<script setup>
defineProps({
  stock: { type: Object, default: null },
})

const formatCount = (n) => `${Number(n ?? 0).toLocaleString("ko-KR")}수`
</script>
