<template>
  <div class="flex items-center justify-center">
    <svg :width="size" :height="size" viewBox="0 0 120 120" class="overflow-visible">
      <!-- base ring -->
      <circle
        cx="60" cy="60" :r="r"
        fill="none" :stroke-width="stroke"
        class="stroke-slate-200"
      />
      <!-- segments -->
      <g transform="rotate(-90 60 60)">
        <template v-for="(seg, idx) in segments" :key="idx">
          <circle
            cx="60" cy="60" :r="r"
            fill="none" :stroke-width="stroke"
            :stroke-dasharray="`${seg.len} ${circumference - seg.len}`"
            :stroke-dashoffset="seg.offset"
            :class="seg.className"
            stroke-linecap="butt"
          />
        </template>
      </g>

      <!-- hole -->
      <circle cx="60" cy="60" :r="r - stroke / 2" class="fill-white" />
    </svg>
  </div>

  <!-- labels (간단) -->
  <div class="mt-3 grid grid-cols-2 gap-2 text-sm text-slate-700">
    <div v-for="(a, i) in allocation" :key="i" class="flex items-center gap-2">
      <span class="h-2 w-2 rounded-full" :class="dotClass(i)"></span>
      <span class="truncate">{{ a.label }}</span>
      <span class="ml-auto font-semibold">{{ a.value }}%</span>
    </div>
  </div>
</template>

<script setup>
  import { defineProps, computed } from "vue"

  const props = defineProps({
    allocation: { type: Array, required: true }, // [{label,value}]
    size: { type: Number, default: 260 },
  })

  const r = 42
  const stroke = 18
  const circumference = 2 * Math.PI * r

  const colorClasses = [
    "stroke-blue-700",
    "stroke-blue-600",
    "stroke-blue-500",
    "stroke-blue-300",
  ]

  const segments = computed(() => {
    let acc = 0
    return props.allocation.map((a, idx) => {
      const len = (Math.max(0, a.value) / 100) * circumference
      const offset = -acc
      acc += len
      return {
        len,
        offset,
        className: colorClasses[idx % colorClasses.length],
      }
    })
  })

  function dotClass(i) {
  const map = ["bg-blue-700", "bg-blue-600", "bg-blue-500", "bg-blue-300"]
    return map[i % map.length]
  }
</script>
