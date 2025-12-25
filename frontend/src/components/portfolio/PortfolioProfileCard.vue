<template>
  <div class="relative rounded-xl border border-gray-200 bg-white shadow-lg overflow-hidden">
    <!-- Header with gradient -->
    <div class="bg-gradient-to-r from-blue-600 to-blue-700 px-5 py-6">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-4 flex-1 min-w-0">
          <div class="flex h-16 w-16 shrink-0 items-center justify-center rounded-full bg-white/25 backdrop-blur-sm text-white text-2xl font-bold shadow-lg ring-2 ring-white/20">
            {{ user.avatarLetter }}
          </div>
          <div class="min-w-0 flex-1">
            <div class="text-xl font-bold text-white mb-0.5 truncate">{{ user.name }}</div>
            <div class="text-xs text-blue-50 leading-relaxed">{{ user.subtitle }}</div>
          </div>
        </div>
        <button 
          @click="goEdit"
          class="ml-3 flex shrink-0 flex-col items-center justify-center gap-0.5 rounded-lg bg-white/20 backdrop-blur-sm px-2.5 py-2 text-white hover:bg-white/30 transition-all shadow-sm hover:shadow-md"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 20h9"/>
            <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>
          </svg>
          <span class="text-[9px] font-bold">편집</span>
        </button>
      </div>
    </div>

    <!-- Total Asset Section -->
    <div class="px-5 py-5 bg-gradient-to-br from-gray-50 via-white to-gray-50 border-b border-gray-100">
      <div class="mb-1.5 text-xs font-semibold text-gray-400 uppercase tracking-wide">총 자산가격</div>
      <div class="text-3xl font-black tracking-tight text-gray-900">
        {{ totalAssetText }}
      </div>
    </div>

    <div class="px-5 pb-5">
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