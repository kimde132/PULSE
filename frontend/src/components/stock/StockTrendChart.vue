<template>
  <div class="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
    <div class="mb-4 flex items-center justify-between">
      <div class="text-base font-bold text-gray-900">가격 & 감정 추세</div>
      <div class="flex items-center gap-2 text-xs">
        <span class="flex items-center gap-1">
          <span class="h-2 w-2 rounded-full bg-blue-500"></span> 가격
        </span>
        <span class="flex items-center gap-1">
          <span class="h-2 w-2 rounded-full bg-red-500"></span> 감정 점수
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
  // 실제 감정 점수 데이터 사용
  const sentiments = rawData.map(d => d.sentiment_score || 50)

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
        label: '감정 점수',
        data: sentiments,
        borderColor: '#ef4444', // red-500 (긍정적일 때)
        backgroundColor: 'rgba(239, 68, 68, 0.1)',
        yAxisID: 'y1', // 오른쪽 Y축 사용
        borderWidth: 2,
        pointRadius: 3,
        pointHoverRadius: 5,
        tension: 0.4,
        fill: true,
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