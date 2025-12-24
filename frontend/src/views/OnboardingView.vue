<template>
  <div class="min-h-screen bg-gray-50 py-12 px-4 flex flex-col items-center">
    
    <div class="text-center mb-10">
      <h1 class="text-3xl font-bold text-gray-900 mb-2">포트폴리오 구성 📁</h1>
      <p class="text-gray-600">
        보유하고 계신 주식을 검색해서 추가해주세요.<br>
        하나씩 입력하고 <strong>[추가하기]</strong>를 누르면 저장됩니다.
      </p>
    </div>

    <div class="w-full max-w-md mb-8">
      <StockSearch @stock-added="handleStockAdded" />
    </div>

    <div v-if="addedList.length > 0" class="w-full max-w-md bg-white rounded-lg shadow p-6 mb-8">
      <h3 class="font-bold text-gray-800 mb-4 border-b pb-2">방금 추가된 종목들 ✅</h3>
      <ul class="space-y-2">
        <li v-for="(item, index) in addedList" :key="index" class="flex justify-between text-sm">
          <span>{{ item.name }}</span>
          <span class="font-mono text-blue-600">{{ item.quantity }}주</span>
        </li>
      </ul>
    </div>

    <button 
      @click="finishOnboarding" 
      class="w-full max-w-md bg-gray-900 text-white py-3 rounded-lg font-bold text-lg hover:bg-gray-800 transition shadow-lg flex justify-center items-center gap-2"
    >
      <span>모든 등록을 마쳤어요 (메인으로 이동)</span>
      <span>→</span>
    </button>

  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import StockSearch from '@/components/account/StockSearch.vue'

const router = useRouter()
const addedList = ref([]) // 화면에 보여줄 임시 리스트

// 자식 컴포넌트(StockSearch)에서 추가 성공하면 실행됨
const handleStockAdded = (stockInfo) => {
  // 화면 목록에 추가 (DB엔 이미 저장됨)
  addedList.value.push(stockInfo)
}

const finishOnboarding = () => {
  // 이미 추가할 때마다 DB에 저장했으므로, 그냥 이동만 하면 됨
  router.push({ name: 'home' })
}
</script>