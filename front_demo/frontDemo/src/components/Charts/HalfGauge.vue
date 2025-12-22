<template>
  <div class="w-full">
    <div class="relative mx-auto aspect-[2/1] w-full max-w-sm overflow-hidden">
      <div class="absolute inset-0 rounded-t-full bg-slate-100"></div>

      <!-- 채워진 영역(반원) -->
      <div
        class="absolute inset-0 rounded-t-full bg-blue-600"
        :style="{ clipPath: clip }"
      ></div>

      <!-- 가운데 뚫린 부분 -->
      <div class="absolute bottom-0 left-1/2 h-[70%] w-[70%] -translate-x-1/2 rounded-t-full bg-white"></div>

      <div class="absolute bottom-6 left-1/2 -translate-x-1/2 text-center">
        <div class="text-6xl font-extrabold text-blue-600">{{ value }}</div>
        <div class="mt-1 text-xl font-extrabold text-blue-600">{{ label }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  value: { type: Number, default: 92 }, // 0~100
  label: { type: String, default: "매우 긍정" },
});

const clip = computed(() => {
  const v = Math.max(0, Math.min(100, props.value));
  return `polygon(0% 100%, 0% 0%, ${v}% 0%, ${v}% 100%)`;
});
</script>