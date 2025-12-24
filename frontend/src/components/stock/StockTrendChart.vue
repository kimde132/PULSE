<template>
  <div class="rounded-2xl border bg-white p-6 shadow-sm">
    <div class="mb-4 flex items-center justify-between">
      <div class="text-base font-semibold text-gray-900">추세</div>
      <div class="flex items-center gap-2 text-xs">
        <span class="flex items-center gap-1">
          <span class="h-2 w-2 rounded-full bg-blue-500"></span> 가격
        </span>
        <span class="flex items-center gap-1">
          <span class="h-2 w-2 rounded-full bg-gray-300"></span> 감정
        </span>
      </div>
    </div>

    <div class="relative h-64 w-full">
      <Line v-if="chartData.labels.length > 0" :data="chartData" :options="chartOptions" />
      <div v-else class="flex h-full items-center justify-center text-sm text-gray-400">
        데이터를 불러오는 중입니다...
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'
import { Line } from 'vue-chartjs'
import { useStockStore } from "@/stores/stock"

// Chart.js 등록
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
)

const store = useStockStore()

// 차트 데이터 구성
const chartData = computed(() => {
  const rawData = store.chartData
  
  if (!rawData || rawData.length === 0) {
    return { labels: [], datasets: [] }
  }

  const labels = rawData.map(d => d.date) // X축: 날짜
  const prices = rawData.map(d => d.close_price) // Y축: 가격
  // 감정 점수는 50으로 고정 (데이터 개수만큼 50으로 채움)
  const sentiments = new Array(rawData.length).fill(50)

  return {
    labels,
    datasets: [
      {
        label: '가격',
        data: prices,
        borderColor: '#3b82f6', // blue-500
        backgroundColor: '#3b82f6',
        yAxisID: 'y',
        tension: 0.3,
        pointRadius: 2,
      },
      {
        label: '감정',
        data: sentiments,
        borderColor: '#d1d5db', // gray-300
        backgroundColor: '#d1d5db',
        yAxisID: 'y1', // 오른쪽 Y축 사용
        borderDash: [5, 5], // 점선
        pointRadius: 0,
        tension: 0,
      }
    ]
  }
})

// 차트 옵션 (Y축 2개 설정)
const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  interaction: {
    mode: 'index',
    intersect: false,
  },
  scales: {
    y: {
      type: 'linear',
      display: true,
      position: 'left',
      grid: { display: false },
    },
    y1: {
      type: 'linear',
      display: true,
      position: 'right',
      min: 0,
      max: 100, // 감정 점수는 0~100 고정
      grid: {
        drawOnChartArea: true, // 오른쪽 축 그리드만 표시
      },
    },
  },
  plugins: {
    legend: { display: false } // 커스텀 범례 사용하므로 숨김
  }
}
</script>