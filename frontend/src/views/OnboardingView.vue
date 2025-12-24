<template>
  <div class="min-h-screen bg-gray-50 flex flex-col items-center pt-20 px-4">
    <div class="text-center mb-10">
      <h1 class="text-3xl font-bold text-gray-900 mb-3">환영합니다! 🎉</h1>
      <p class="text-gray-600 text-lg">
        포트폴리오 분석을 위해<br>
        보유하고 계신 종목이나 관심 종목을 등록해주세요.
      </p>
    </div>

    <div class="w-full max-w-lg mb-12">
      <StockSearch />
    </div>

    <button 
      @click="goToMain" 
      class="text-blue-600 hover:text-blue-800 font-semibold flex items-center gap-2 transition-colors"
    >
      <span>등록 완료하고 메인으로 이동</span>
      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3"></path></svg>
    </button>
  </div>
</template>

<script setup>
import StockSearch from '@/components/account/StockSearch.vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const goToMain = () => {
  router.push({ name: 'home' })
}
</script>