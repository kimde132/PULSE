<template>
  <div class="rounded-2xl border bg-white shadow-sm">
    <!-- Tabs -->
    <div class="flex items-center gap-6 border-b px-6 pt-4">
      <button
        v-for="t in tabs"
        :key="t.key"
        type="button"
        class="pb-3 text-sm font-semibold"
        :class="active === t.key ? 'text-blue-600 border-b-2 border-blue-600' : 'text-gray-500 hover:text-gray-700'"
        @click="active = t.key"
      >
        {{ t.label }}
      </button>
    </div>

    <!-- Body -->
    <div class="p-6">
      <AnalysisTab v-if="active === 'analysis'" :stock="stock" />
      <MediaTab v-else-if="active === 'media'" :stock="stock" />
      <CommunityTab v-else :stock="stock" />
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue"

import AnalysisTab from "@/components/stock/tabs/AnalysisTab.vue"
import MediaTab from "@/components/stock/tabs/MediaTab.vue"
import CommunityTab from "@/components/stock/tabs/CommunityTab.vue"

defineProps({
  stock: { type: Object, default: null },
})

const tabs = [
  { key: "analysis", label: "분석" },
  { key: "media", label: "미디어" },
  { key: "community", label: "커뮤니티" },
]

const active = ref("analysis")
</script>
