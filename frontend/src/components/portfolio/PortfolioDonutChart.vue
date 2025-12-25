<template>
  <div class="flex items-center justify-center">
    <svg :width="size" :height="size" viewBox="0 0 120 120" class="overflow-visible">
      <circle
        cx="60" cy="60" :r="r"
        fill="none" :stroke-width="stroke"
        class="stroke-slate-200"
      />
      <g transform="rotate(-90 60 60)">
        <template v-for="(seg, idx) in segments" :key="idx">
          <circle
            cx="60" cy="60" :r="r"
            fill="none" :stroke-width="stroke"
            :stroke-dasharray="`${seg.len} ${circumference - seg.len}`"
            :stroke-dashoffset="seg.offset"
            :style="{ stroke: seg.color }"
            stroke-linecap="butt"
          />
        </template>
      </g>

      <circle cx="60" cy="60" :r="r - stroke / 2" class="fill-white" />
    </svg>
  </div>

  </template>

<script setup>
import { defineProps, computed } from "vue"

const props = defineProps({
  allocation: { type: Array, required: true }, // [{label,value}]
  size: { type: Number, default: 260 },
  colors: { type: Array, required: true } // 부모로부터 색상 배열 받기
})

const r = 42
const stroke = 18
const circumference = 2 * Math.PI * r

// 기존 colorClasses 제거 및 props.colors 사용

const segments = computed(() => {
  let acc = 0
  return props.allocation.map((a, idx) => {
    const len = (Math.max(0, a.value) / 100) * circumference
    const offset = -acc
    acc += len
    return {
      len,
      offset,
      color: props.colors[idx % props.colors.length], // 색상 할당
    }
  })
})
</script>