<template>
  <div class="w-full max-w-md mx-auto p-4 bg-white rounded-lg shadow border border-gray-200">
    
    <div class="flex gap-2 mb-4">
      <input 
        type="text" 
        v-model="keyword" 
        @keyup.enter="executeSearch"
        placeholder="종목명 입력 (예: 삼성전자)"
        class="flex-1 px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
      />
      <button 
        @click="executeSearch"
        class="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition font-medium whitespace-nowrap"
      >
        검색
      </button>
    </div>

    <div v-if="searchResults.length > 0 && !selectedStock" class="mb-4">
      <p class="text-sm text-gray-500 mb-2">검색 결과 {{ searchResults.length }}건</p>
      <ul class="border border-gray-200 rounded-md max-h-40 overflow-y-auto">
        <li 
          v-for="stock in searchResults" 
          :key="stock.stock_id"
          @click="selectStock(stock)"
          class="px-4 py-3 hover:bg-gray-50 cursor-pointer border-b last:border-b-0 flex justify-between items-center"
        >
          <span class="font-bold text-gray-800">{{ stock.stock_name }}</span>
          <span class="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">{{ stock.stock_id }}</span>
        </li>
      </ul>
    </div>

    <div v-if="isSearched && searchResults.length === 0" class="text-center py-4 text-gray-500">
      검색 결과가 없습니다.
    </div>

    <div v-if="selectedStock" class="bg-blue-50 p-4 rounded-md border border-blue-100">
      <div class="flex justify-between items-start mb-4">
        <div>
          <span class="text-xs text-blue-600 font-bold mb-1 block">선택된 종목</span>
          <h3 class="text-lg font-bold text-gray-900">{{ selectedStock.stock_name }}</h3>
        </div>
        <button @click="resetSelection" class="text-gray-400 hover:text-gray-600">✕</button>
      </div>

      <div class="flex items-end gap-2">
        <div class="flex-1">
          <label class="block text-xs font-medium text-gray-700 mb-1">보유 수량</label>
          <input 
            type="number" 
            v-model="quantity" 
            min="1" 
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <button 
          @click="addStock"
          class="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 font-bold h-[42px]"
        >
          추가하기
        </button>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useStockStore } from '@/stores/stock'

// 부모 컴포넌트(OnboardingView)에게 "추가 완료됐어!"라고 알리기 위한 이벤트 정의
const emit = defineEmits(['stock-added'])

const store = useStockStore()
const keyword = ref('')
const searchResults = ref([])
const isSearched = ref(false) // 검색을 수행했는지 여부
const selectedStock = ref(null)
const quantity = ref(1)

// [1] 검색 버튼 클릭 시 실행
const executeSearch = () => {
  if (!keyword.value.trim()) {
    alert('검색어를 입력해주세요.')
    return
  }
  
  isSearched.value = false
  selectedStock.value = null // 재검색 시 선택 초기화
  
  store.searchStocks(keyword.value)
    .then((res) => {
      searchResults.value = res.data
      isSearched.value = true
    })
    .catch((err) => {
      console.error(err)
      alert('검색 중 오류가 발생했습니다. (잠시 후 다시 시도해주세요)')
    })
}

// [2] 리스트에서 종목 선택
const selectStock = (stock) => {
  selectedStock.value = stock
  searchResults.value = [] // 선택하면 리스트 숨김
  isSearched.value = false
}

// [3] 선택 취소
const resetSelection = () => {
  selectedStock.value = null
  quantity.value = 1
}

// [4] 최종 추가 (DB 저장)
const addStock = () => {
  if (!selectedStock.value) return

  const payload = {
    stock_id: selectedStock.value.stock_id,
    quantity: quantity.value
  }

  // API 호출하여 DB에 저장
  store.addPortfolio(payload)
    .then(() => {
      // 성공 시 부모에게 알림 (어떤 종목을 추가했는지 전달)
      emit('stock-added', {
        name: selectedStock.value.stock_name,
        quantity: quantity.value
      })

      // 입력창 초기화 (다음 종목 입력을 위해)
      alert(`${selectedStock.value.stock_name} 추가 완료!`)
      keyword.value = ''
      selectedStock.value = null
      quantity.value = 1
      isSearched.value = false
    })
    .catch((err) => {
      const msg = err.response?.data?.message || '등록 실패'
      alert(msg)
    })
}
</script>