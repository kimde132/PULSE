<template>
  <div class="grid grid-cols-12 gap-8">
    <!-- LEFT: table -->
    <div class="col-span-12 lg:col-span-7">
      <h2 class="text-2xl font-extrabold text-slate-900 mb-4">국내 주식 시장 감정 현황</h2>

      <BaseCard className="p-6">
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead class="text-slate-500">
              <tr class="border-b border-slate-200">
                <th class="py-3 text-left font-semibold">주식명</th>
                <th class="py-3 text-right font-semibold">가격</th>
                <th class="py-3 text-right font-semibold">%변화</th>
                <th class="py-3 text-right font-semibold">댓글 수</th>
                <th class="py-3 text-right font-semibold">감정 점수</th>
                <th class="py-3 text-right font-semibold"></th>
              </tr>
            </thead>

            <tbody class="text-slate-800">
              <tr v-for="(r, idx) in marketRows" :key="idx" class="border-b border-slate-100 last:border-0">
                <td class="py-4">
                  <div class="font-semibold">{{ r.name }}</div>
                  <div class="text-xs text-slate-400">{{ r.code }}</div>
                </td>
                <td class="py-4 text-right font-semibold">{{ r.price.toLocaleString() }}원</td>
                <td
                  class="py-4 text-right font-semibold"
                  :class="r.change < 0 ? 'text-rose-500' : 'text-emerald-600'"
                >
                  {{ r.change.toFixed(2) }}%
                </td>
                <td class="py-4 text-right">{{ r.comments }}수</td>
                <td class="py-4 text-right">
                  <span class="inline-flex items-center justify-center h-10 w-10 rounded-full bg-blue-600 text-white font-extrabold">
                    {{ r.score }}
                  </span>
                </td>
                <td class="py-4 text-right">
                  <Sparkline :data="r.spark" />
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </BaseCard>
    </div>

    <!-- RIGHT: hot cards -->
    <div class="col-span-12 lg:col-span-5">
      <h2 class="text-2xl font-extrabold text-slate-900 mb-4">오늘의 핫 종목</h2>

      <div class="space-y-5">
        <HotCard title="삼성전자" score="9.6"
          desc="삼성전자 연역에 결과는 디테일로 삼척하가결 아이버 최고과 경록 현장의 이논해 고객혐으로 강강 제..." />
        <HotCard title="카카오" score="8.6"
          desc="삼성전자 카카오 #!515R좌 인각 유담 가강향 이이버 최고과 논목 평가 주는, 강제료의 생가 합포 지..." />
        <HotCard title="네이버" score="7.5"
          desc="네이버 새올라가 피리 40K 한강 전사에서 열염정도의 침자 하인 장엄리언이리 역중으로 이재로 협..." />

        <BaseCard className="p-6">
          <div class="text-xl font-extrabold text-slate-900">시장 요약</div>
          <div class="mt-1 text-xs text-slate-500">최대 밀입백 다지한 시장 요약 레포트</div>
          <div class="mt-5 h-24">
            <Sparkline :data="summarySpark" />
          </div>
        </BaseCard>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";
import BaseCard from "../components/BaseCard.vue";
import Sparkline from "../components/Charts/Sparkline.vue";

const makeSpark = (seed = 70) =>
  Array.from({ length: 20 }).map((_, i) => seed + Math.sin(i / 2) * 6 + (i % 4) * 1.2);

const marketRows = computed(() => [
  { name: "삼성전자", code: "CINZZCRP", price: 13300, change: -1.47, comments: 99, score: 99, spark: makeSpark(72) },
  { name: "카카오", code: "카카오AB", price: 28500, change: -2.03, comments: 196, score: 82, spark: makeSpark(66) },
  { name: "네이버", code: "UAIVR", price: 14500, change: -1.83, comments: 564, score: 80, spark: makeSpark(68) },
  { name: "삼성전자", code: "삼성전자전환", price: 17000, change: -0.55, comments: 111, score: 85, spark: makeSpark(70) },
  { name: "카중노더라이", code: "잔칩대래픽", price: 8500, change: -1.33, comments: 137, score: 70, spark: makeSpark(62) },
  { name: "네이버", code: "노베니사안전당", price: 9000, change: -0.03, comments: 219, score: 67, spark: makeSpark(60) },
  { name: "캐프비스텍", code: "인터버", price: 4800, change: -0.37, comments: 75, score: 53, spark: makeSpark(56) },
]);

const summarySpark = makeSpark(64);

const HotCard = {
  props: { title: String, score: String, desc: String },
  components: { BaseCard },
  template: `
    <BaseCard className="p-6">
      <div class="flex items-start justify-between gap-4">
        <div>
          <div class="text-xl font-extrabold text-slate-900">{{ title }}</div>
          <div class="mt-1 text-xs text-slate-500">오늘 핫 종목</div>
          <p class="mt-3 text-sm text-slate-600 leading-relaxed line-clamp-2">{{ desc }}</p>
        </div>
        <div class="h-14 w-14 rounded-full bg-blue-600 text-white flex items-center justify-center font-extrabold">
          {{ score }}
        </div>
      </div>
    </BaseCard>
  `,
};
</script>
