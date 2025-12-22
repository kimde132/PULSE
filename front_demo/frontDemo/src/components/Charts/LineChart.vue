<template>
  <div class="h-[180px] w-full">
    <canvas ref="canvasEl"></canvas>
  </div>
</template>

<script setup>
import { onMounted, onBeforeUnmount, ref, watch } from "vue";
import {
  Chart,
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  CategoryScale,
  Tooltip,
  Legend,
} from "chart.js";

Chart.register(LineController, LineElement, PointElement, LinearScale, CategoryScale, Tooltip, Legend);

const props = defineProps({
  labels: { type: Array, default: () => [] },
  seriesA: { type: Array, default: () => [] }, // 가격
  seriesB: { type: Array, default: () => [] }, // 매우 긍정
  legendA: { type: String, default: "가격" },
  legendB: { type: String, default: "매우 긍정" },
});

const canvasEl = ref(null);
let chart;

function render() {
  if (!canvasEl.value) return;
  if (chart) chart.destroy();

  chart = new Chart(canvasEl.value, {
    type: "line",
    data: {
      labels: props.labels,
      datasets: [
        {
          label: props.legendA,
          data: props.seriesA,
          tension: 0.35,
          borderWidth: 2,
          pointRadius: 0,
          fill: false,
        },
        {
          label: props.legendB,
          data: props.seriesB,
          tension: 0.35,
          borderWidth: 2,
          pointRadius: 0,
          fill: false,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "top" } },
      scales: {
        x: { grid: { display: false } },
        y: { grid: { color: "rgba(148,163,184,0.25)" } },
      },
    },
  });
}

onMounted(render);
watch(() => [props.labels, props.seriesA, props.seriesB], render, { deep: true });
onBeforeUnmount(() => chart?.destroy());
</script>