<template>
  <div class="relative rounded-xl border border-gray-200 bg-white shadow-lg">
    <!-- Header with gradient -->
    <div class="border-b border-gray-100 bg-gradient-to-r from-blue-600 to-blue-700 px-6 py-6">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-4">
          <div class="flex h-16 w-16 items-center justify-center rounded-full bg-white/20 backdrop-blur-sm text-white text-2xl font-bold shadow-lg">
            {{ user.avatarLetter }}
          </div>
          <div>
            <div class="text-xl font-bold text-white">{{ user.name }}</div>
            <div class="text-sm text-blue-100">{{ user.subtitle }}</div>
          </div>
        </div>
        <button 
          @click="goEdit"
          class="flex items-center gap-1.5 rounded-lg bg-white/20 backdrop-blur-sm px-4 py-2 text-xs font-bold text-white hover:bg-white/30 transition-all shadow-sm"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
          편집
        </button>
      </div>
    </div>

    <!-- Total Asset Section -->
    <div class="px-6 py-6 bg-gradient-to-br from-gray-50 to-white">
      <div class="mb-2 text-sm font-semibold text-gray-500">총 자산가격</div>
      <div class="text-4xl font-bold tracking-tight text-gray-900">
        {{ totalAssetText }}
      </div>
    </div>

    <div class="px-6 pb-6">
      <slot />
    </div>
  </div>
</template>

<script setup>
  import { defineProps } from 'vue'
  import { useRouter } from 'vue-router' // [NEW] 라우터 사용

  defineProps({
    user: { type: Object, required: true },
    totalAssetText: { type: String, required: true },
  })

  // [NEW] 편집 페이지 이동 로직
  const router = useRouter()
  const goEdit = () => {
    router.push({ name: 'PortfolioEdit' })
  }
</script>