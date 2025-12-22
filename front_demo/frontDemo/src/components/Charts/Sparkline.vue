<template>
  <div class="h-10 w-28">
    <canvas ref="canvasEl"></canvas>
  </div>
</template>

<script setup>
import { onMounted, onBeforeUnmount, ref, watch } from "vue";
import { Chart, LineController, LineElement, PointElement, LinearScale, CategoryScale } from "chart.js";

Chart.register(LineController, LineElement, PointElement, LinearScale, CategoryScale);

const props = defineProps({
  data: { type: Array, default: () => [] },
});

const canvasEl = ref(null);
let chart;

function render() {
  if (!canvasEl.value) return;
  if (chart) chart.destroy();

  chart = new Chart(canvasEl.value, {
    type: "line",
    data: {
      labels: props.data.map((_, i) => i),
      datasets: [
        {
          data: props.data,
          tension: 0.35,
          borderWidth: 2,
          pointRadius: 0,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { enabled: false } },
      scales: { x: { display: false }, y: { display: false } },
    },
  });
}

onMounted(render);
watch(() => props.data, render, { deep: true });
onBeforeUnmount(() => chart?.destroy());
</script>