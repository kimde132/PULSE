<template>
  <div class="grid grid-cols-12 gap-8">
    <!-- LEFT -->
    <div class="col-span-12 lg:col-span-4">
      <h2 class="text-2xl font-extrabold text-slate-900 mb-4">내 자산 '데테일</h2>

      <BaseCard className="p-6">
        <div class="flex items-center gap-4">
          <div class="h-14 w-14 rounded-full bg-slate-500 text-white flex items-center justify-center font-extrabold">
            P
          </div>
          <div>
            <div class="text-2xl font-extrabold text-slate-900">김이정</div>
            <div class="text-sm text-slate-500">사용자 부터에 1 건계 열항</div>
          </div>
        </div>

        <div class="mt-8 text-sm text-slate-500">총 자산가격</div>
        <div class="text-4xl font-extrabold text-slate-900 mt-1">2,38,000원</div>

        <div class="mt-8">
          <DoughnutChart :labels="doughLabels" :values="doughValues" />
        </div>
      </BaseCard>
    </div>

    <!-- RIGHT -->
    <div class="col-span-12 lg:col-span-8 space-y-6">
      <div>
        <h2 class="text-2xl font-extrabold text-slate-900 mb-4">맞춤 추천</h2>

        <BaseCard className="p-6">
          <div class="text-2xl font-extrabold text-slate-900">
            🚗 자동차 섹터에 관심이 많으시네요?<br />
            지금 가장 핫한 종목은 <span class="text-blue-600">기아</span>입니다.
          </div>

          <div class="mt-6 rounded-2xl border border-slate-200 bg-white p-5 flex items-center justify-between">
            <div>
              <div class="text-xl font-extrabold text-slate-900">기아</div>
              <div class="text-sm text-slate-500">오늘 핫 종목</div>
            </div>
            <div class="h-14 w-14 rounded-full bg-blue-600 text-white flex items-center justify-center font-extrabold">
              88
            </div>
          </div>

          <button
            class="mt-4 w-full rounded-xl bg-blue-600 py-4 text-white font-extrabold shadow-lg shadow-blue-600/20"
          >
            적용 보기
          </button>

          <div class="mt-4 rounded-xl bg-slate-100 border border-slate-200 p-4">
            <div class="text-sm font-extrabold text-slate-700">이유</div>
            <div class="text-sm text-slate-600 mt-1">최근 수주 관련 긍정 여론 급증</div>
          </div>
        </BaseCard>
      </div>

      <div>
        <h2 class="text-2xl font-extrabold text-slate-900 mb-4">보유 종목 행동 가이드</h2>
        <BaseCard className="p-6">
          <div class="text-sm text-slate-500">보유 종목 행동 가이드를 게 해보세요.</div>
          <div class="mt-6 grid grid-cols-3 gap-4">
            <GuideCard title="리밸런싱" desc="비중 조절 제안" />
            <GuideCard title="리스크" desc="변동성 체크" />
            <GuideCard title="뉴스" desc="이슈 요약" />
          </div>
        </BaseCard>
      </div>
    </div>
  </div>
</template>

<script setup>
import BaseCard from "../components/BaseCard.vue";
import DoughnutChart from "../components/Charts/DoughnutChart.vue";

const doughLabels = ["반도체", "자동차", "적용", "전평치"];
const doughValues = [40, 30, 10, 10];

const GuideCard = {
  props: { title: String, desc: String },
  components: { BaseCard },
  template: `
    <div class="rounded-2xl border border-slate-200 bg-white p-4">
      <div class="text-base font-extrabold text-slate-900">{{ title }}</div>
      <div class="text-sm text-slate-500 mt-1">{{ desc }}</div>
      <div class="mt-4 h-2 rounded-full bg-slate-100 overflow-hidden">
        <div class="h-full w-2/3 bg-blue-600/60"></div>
      </div>
    </div>
  `,
};
</script>
