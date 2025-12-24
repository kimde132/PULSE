
<template>
  <div class="rounded-2xl border bg-white p-6 shadow-sm">
    <div class="flex items-center justify-between">
      <div class="text-base font-semibold text-gray-900">추세</div>

      <div class="flex items-center gap-4 text-xs text-gray-500">
        <div class="flex items-center gap-2">
          <span class="inline-block h-2.5 w-6 rounded bg-blue-600"></span>
          <span>가격</span>
        </div>
        <div class="flex items-center gap-2">
          <span class="inline-block h-2.5 w-6 rounded bg-gray-400"></span>
          <span>감정</span>
        </div>
      </div>
    </div>

    <!-- Chart -->
    <div class="mt-4 rounded-2xl bg-slate-50 p-4">
      <svg viewBox="0 0 760 260" class="h-56 w-full">
        <!-- grid -->
        <g stroke="#E5E7EB" stroke-width="1">
          <line v-for="x in 6" :key="'vx'+x" :x1="x*110" y1="10" :x2="x*110" y2="240" />
          <line v-for="y in 5" :key="'hy'+y" x1="40" :y1="y*45" x2="740" :y2="y*45" />
        </g>

        <!-- y labels left (price) -->
        <g fill="#6B7280" font-size="11">
          <text x="0" y="55">18,500</text>
          <text x="0" y="100">17,000</text>
          <text x="0" y="145">14,500</text>
          <text x="0" y="190">10,000</text>
          <text x="0" y="235">8,000</text>
        </g>

        <!-- y labels right (sentiment) -->
        <g fill="#6B7280" font-size="11">
          <text x="720" y="55">100</text>
          <text x="725" y="100">90</text>
          <text x="725" y="145">80</text>
          <text x="725" y="190">70</text>
          <text x="725" y="235">65</text>
        </g>

        <!-- lines -->
        <path
          :d="pricePath"
          fill="none"
          stroke="#2563EB"
          stroke-width="3"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
        <path
          :d="sentimentPath"
          fill="none"
          stroke="#9CA3AF"
          stroke-width="3"
          stroke-linecap="round"
          stroke-linejoin="round"
        />

        <!-- area under price -->
        <path :d="priceAreaPath" fill="rgba(37, 99, 235, 0.12)" />

        <!-- x labels -->
        <g fill="#6B7280" font-size="11">
          <text x="60" y="255">01-26</text>
          <text x="190" y="255">01-31</text>
          <text x="320" y="255">04-31</text>
          <text x="450" y="255">07-21</text>
          <text x="580" y="255">01-21</text>
          <text x="690" y="255">05-30</text>
        </g>
      </svg>
    </div>

    <div class="mt-3 text-xs text-gray-400">
      * 차트는 목업입니다. (나중에 Chart.js/ECharts로 교체)
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue"

const props = defineProps({
  stock: { type: Object, default: null },
})

// 종목별로 모양이 조금씩 다르게 보이도록 seed 느낌만 줌
const seed = computed(() => {
  const code = String(props.stock?.code ?? "")
  let s = 0
  for (let i = 0; i < code.length; i++) s += code.charCodeAt(i)
  return s % 10
})

const makeSeries = (base, wobble) => {
  const s = seed.value
  return [
    base - 10 + s,
    base - 35 + s * 2,
    base - 18 + s,
    base - 50 + s * 3,
    base - 28 + s * 2,
    base - 12 + s,
    base - 22 + s,
  ].map((v, i) => v + (i % 2 === 0 ? wobble : -wobble))
}

const priceSeries = computed(() => makeSeries(170, 6))
const sentimentSeries = computed(() => makeSeries(140, 4))

const pointsToPath = (pts) => {
  // pts: [{x,y}, ...]
  return pts.map((p, i) => (i === 0 ? `M ${p.x} ${p.y}` : `L ${p.x} ${p.y}`)).join(" ")
}

const xs = [60, 160, 280, 400, 520, 640, 720]

const pricePts = computed(() =>
  xs.map((x, i) => ({ x, y: priceSeries.value[i] }))
)
const sentimentPts = computed(() =>
  xs.map((x, i) => ({ x, y: sentimentSeries.value[i] }))
)

const pricePath = computed(() => pointsToPath(pricePts.value))
const sentimentPath = computed(() => pointsToPath(sentimentPts.value))

const priceAreaPath = computed(() => {
  const pts = pricePts.value
  if (!pts.length) return ""
  return `${pointsToPath(pts)} L ${pts[pts.length - 1].x} 240 L ${pts[0].x} 240 Z`
})
</script>
