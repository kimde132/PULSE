<template>
  <div class="relative rounded-2xl bg-white shadow-sm ring-1 ring-slate-200 p-6">
    
    <div class="absolute top-6 right-6">
      <button 
        @click="goEdit"
        class="flex items-center gap-1 rounded-lg bg-slate-100 px-3 py-1.5 text-xs font-bold text-slate-600 hover:bg-slate-200 transition"
      >
        <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
        편집
      </button>
    </div>

    <div class="flex items-center gap-4">
      <div class="h-14 w-14 rounded-full bg-slate-500 text-white flex items-center justify-center text-xl font-semibold">
        {{ user.avatarLetter }}
      </div>
      <div>
        <div class="text-xl font-bold text-slate-900">{{ user.name }}</div>
        <div class="text-sm text-slate-500">{{ user.subtitle }}</div>
      </div>
    </div>

    <div class="my-6 h-px bg-slate-200"></div>

    <div class="text-sm text-slate-600">총 자산가격</div>
    <div class="mt-1 text-4xl font-extrabold tracking-tight text-slate-900">
      {{ totalAssetText }}
    </div>

    <slot />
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