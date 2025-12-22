<template>
  <div class="h-[240px] w-full">
    <canvas ref="canvasEl"></canvas>
  </div>
</template>

<script setup>
import { onMounted, onBeforeUnmount, ref, watch } from "vue";
import { Chart, DoughnutController, ArcElement, Tooltip, Legend } from "chart.js";

Chart.register(DoughnutController, ArcElement, Tooltip, Legend);

const props = defineProps({
  labels: { type: Array, default: () => [] },
  values: { type: Array, default: () => [] },
});

const canvasEl = ref(null);
let chart;

function render() {
  if (!canvasEl.value) return;
  if (chart) chart.destroy();

  chart = new Chart(canvasEl.value, {
    type: "doughnut",
    data: {
      labels: props.labels,
      datasets: [{ data: props.values, borderWidth: 2 }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "65%",
      plugins: { legend: { position: "left" } },
    },
  });
}

onMounted(render);
watch(() => [props.labels, props.values], render, { deep: true });
onBeforeUnmount(() => chart?.destroy());
</script>