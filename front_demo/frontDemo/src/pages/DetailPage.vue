<template>
  <div class="grid grid-cols-12 gap-8">
    <!-- LEFT: 게이지 카드 -->
    <div class="col-span-12 lg:col-span-4">
      <h2 class="text-2xl font-extrabold text-slate-900 mb-4">주식 가격 '데테일</h2>

      <BaseCard className="p-6">
        <div class="text-2xl font-extrabold text-slate-900">{{ stock.name }}</div>
        <div class="text-xs text-slate-400 mt-1">{{ stock.code }}</div>

        <div class="mt-3 flex items-baseline gap-3">
          <div class="text-4xl font-extrabold text-slate-900">{{ stock.price.toLocaleString() }}원</div>
          <div class="text-lg font-bold" :class="stock.change < 0 ? 'text-rose-500' : 'text-emerald-600'">
            {{ stock.change.toFixed(2) }}%
          </div>
        </div>

        <div class="mt-6">
          <HalfGauge :value="stock.score" :label="stock.scoreLabel" />
        </div>

        <div class="mt-6 rounded-xl bg-slate-50 border border-slate-100 p-4 flex items-start gap-3">
          <div class="h-8 w-8 rounded-full bg-slate-200 flex items-center justify-center">
            <div class="h-4 w-4 rounded-sm bg-slate-600"></div>
          </div>
          <div>
            <div class="text-sm font-bold text-slate-900">AI 분석 신뢰도:</div>
            <div class="text-sm text-slate-600">스팸 95% 필터링, 긍정 확률 87%</div>
          </div>
        </div>
      </BaseCard>
    </div>

    <!-- RIGHT: 라인차트 + 탭 -->
    <div class="col-span-12 lg:col-span-8">
      <BaseCard className="p-6">
        <div class="h-[240px]">
          <LineChart :labels="labels" :seriesA="priceSeries" :seriesB="posSeries" legendA="가격" legendB="매우 긍정" />
        </div>
      </BaseCard>

      <BaseCard className="mt-6">
        <div class="px-6 pt-5 border-b border-slate-200 flex gap-6 text-sm font-bold">
          <button
            v-for="t in tabs"
            :key="t"
            class="pb-3"
            :class="tab === t ? 'text-blue-600 border-b-2 border-blue-600' : 'text-slate-500'"
            @click="tab = t"
          >
            {{ t }}
          </button>
        </div>

        <div class="p-6">
          <div v-if="tab === '분석'" class="grid grid-cols-2 gap-6">
            <div>
              <div class="text-sm font-bold text-slate-900 mb-2">YouTube</div>
              <ul class="space-y-3 text-sm text-slate-700">
                <li class="flex items-center gap-3">
                  <div class="h-10 w-16 rounded-lg bg-slate-200"></div>
                  <div class="line-clamp-2">삼성전자 2? 불리하게 매우적○ 흥합자 …</div>
                </li>
                <li class="flex items-center gap-3">
                  <div class="h-10 w-16 rounded-lg bg-slate-200"></div>
                  <div class="line-clamp-2">삼성전자 카카오 삼성코5의 보등 …</div>
                </li>
              </ul>
            </div>

            <div>
              <div class="text-sm font-bold text-slate-900 mb-2">뉴스</div>
              <ul class="space-y-3 text-sm text-slate-700">
                <li class="line-clamp-2">삼성전자 2?월 미축조로 성력석 투보 대유 열전</li>
                <li class="line-clamp-2">삼성전자 콩기버 내무게 조회 확인정보 자극</li>
                <li class="line-clamp-2">삼성전자 설트키 700K 1사류로 위치 급자한 먹법</li>
              </ul>
            </div>
          </div>

          <div v-else-if="tab === '미디어'" class="text-sm text-slate-600">
            미디어 탭 컨텐츠 영역(추후 API 연동)
          </div>

          <div v-else class="text-sm text-slate-600">
            커뮤니티 탭 컨텐츠 영역(추후 게시글/댓글 연동)
          </div>
        </div>
      </BaseCard>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from "vue";
import { useRoute } from "vue-router";
import BaseCard from "../components/BaseCard.vue";
import HalfGauge from "../components/Charts/HalfGauge.vue";
import LineChart from "../components/Charts/LineChart.vue";

const route = useRoute();
const tab = ref("분석");
const tabs = ["분석", "미디어", "커뮤니티"];

const stock = computed(() => ({
  name: "삼성전자",
  code: route.params.code ?? "CINZZCRP",
  price: 13300,
  change: -1.47,
  score: 92,
  scoreLabel: "매우 긍정",
}));

const series = Array.from({ length: 120 }).map((_, i) => {
  const base = 12000 + i * 35;
  return {
    label: `2023-${String(1 + Math.floor(i / 30)).padStart(2, "0")}-${String(1 + (i % 30)).padStart(2, "0")}`,
    price: base + Math.sin(i / 6) * 900,
    positive: 70 + Math.cos(i / 8) * 12,
  };
});

const labels = computed(() => series.filter((_, i) => i % 10 === 0).map((d) => d.label));
const priceSeries = computed(() => series.filter((_, i) => i % 10 === 0).map((d) => d.price));
const posSeries = computed(() => series.filter((_, i) => i % 10 === 0).map((d) => d.positive));
</script>
