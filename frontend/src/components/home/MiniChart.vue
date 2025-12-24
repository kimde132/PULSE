<template>
  <div class="h-10 w-32">
    <Line :data="chartData" :options="chartOptions" />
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

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
)

const props = defineProps({
  data: { type: Array, default: () => [] },
  isUp: { type: Boolean, default: true } // 상승/하락에 따라 색상 변경 가능
})

const chartData = computed(() => {
  return {
    // 라벨은 데이터 개수만큼 빈 값으로 채움 (축을 안 보여줄 거라 상관없음)
    labels: props.data.map(() => ''),
    datasets: [
      {
        data: props.data,
        // 상승이면 빨강(또는 파랑), 하락이면 파랑(또는 빨강) - 취향껏 설정
        // 여기서는 깔끔하게 파란색(blue-500)으로 통일하거나 props로 받음
        borderColor: props.isUp ? '#10b981' : '#f43f5e', // Emerald(상승) / Rose(하락)
        borderWidth: 2,
        tension: 0.4, // 곡선 부드럽게
        pointRadius: 0, // 점 숨기기
        pointHoverRadius: 0,
        fill: false,
      }
    ]
  }
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false }, // 범례 숨김
    tooltip: { enabled: false }, // 툴팁 숨김
  },
  scales: {
    x: { display: false }, // X축 숨김
    y: { display: false, min: Math.min(...props.data) * 0.95 }, // Y축 숨김 & 여백 조정
  }
}
</script>