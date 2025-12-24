<template>
  <div class="search-wrapper">
    <div class="relative">
      <div class="input-icon-wrap">
        <svg class="w-5 h-5 text-gray-400 absolute left-3 top-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path></svg>
        
        <input 
          type="text" 
          v-model="keyword" 
          @input="onSearch"
          placeholder="종목명 또는 코드 검색 (예: 삼성전자)"
          class="search-input"
        />
      </div>
      
      <ul v-if="searchResults.length > 0" class="dropdown-list">
        <li 
          v-for="stock in searchResults" 
          :key="stock.stock_id"
          @click="selectStock(stock)"
          class="dropdown-item"
        >
          <div class="flex justify-between items-center">
            <span class="font-bold text-gray-800">{{ stock.stock_name }}</span>
            <span class="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">{{ stock.stock_id }}</span>
          </div>
        </li>
      </ul>
    </div>

    <div v-if="selectedStock" class="selected-card">
      <div class="flex justify-between items-center mb-4 border-b pb-3">
        <h3 class="font-bold text-lg">{{ selectedStock.stock_name }}</h3>
        <button @click="selectedStock = null" class="text-gray-400 hover:text-gray-600 text-sm">✕ 취소</button>
      </div>
      
      <div class="flex flex-col gap-3">
        <div class="action-row">
          <div class="flex items-center gap-2 flex-1">
            <label class="text-sm font-medium text-gray-600">수량</label>
            <input 
              type="number" 
              v-model="quantity" 
              min="1" 
              class="w-20 px-2 py-1 border rounded text-right"
            />
            <span class="text-sm text-gray-500">주</span>
          </div>
          <button @click="registPortfolio" class="btn-primary">보유 등록</button>
        </div>

        <div class="action-row mt-2 pt-2 border-t border-dashed">
          <span class="text-sm text-gray-500 flex-1">간편하게 관찰만 하고 싶다면?</span>
          <button @click="registWatchlist" class="btn-secondary">관심 등록</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useStockStore } from '@/stores/stock'

const store = useStockStore()
const keyword = ref('')
const searchResults = ref([])
const selectedStock = ref(null)
const quantity = ref(1)

// 검색 함수
const onSearch = () => {
  if (keyword.value.trim().length < 1) {
    searchResults.value = []
    return
  }
  store.searchStocks(keyword.value)
    .then((res) => {
      searchResults.value = res.data
    })
    .catch((err) => console.log(err))
}

// 종목 선택 시
const selectStock = (stock) => {
  selectedStock.value = stock
  keyword.value = ''
  searchResults.value = []
  quantity.value = 1
}

// 보유 종목 등록
const registPortfolio = () => {
  if (!selectedStock.value) return
  
  const payload = {
    stock_id: selectedStock.value.stock_id,
    quantity: quantity.value
  }
  
  store.addPortfolio(payload)
    .then(() => {
      alert(`[${selectedStock.value.stock_name}] 보유 종목 추가 완료!`)
      selectedStock.value = null
    })
    .catch((err) => {
      // 에러 메시지 처리 (이미 등록됨 등)
      const msg = err.response?.data?.message || '등록 중 오류가 발생했습니다.'
      alert(msg)
    })
}

// 관심 종목 등록
const registWatchlist = () => {
  if (!selectedStock.value) return

  const payload = {
    stock_id: selectedStock.value.stock_id
  }

  store.addWatchlist(payload)
    .then(() => {
      alert(`[${selectedStock.value.stock_name}] 관심 종목 추가 완료!`)
      selectedStock.value = null
    })
    .catch((err) => {
      const msg = err.response?.data?.message || '등록 중 오류가 발생했습니다.'
      alert(msg)
    })
}
</script>

<style scoped>
.search-wrapper {
  width: 100%;
  max-width: 480px; /* 적절한 너비 제한 */
  margin: 0 auto;
}
.search-input {
  width: 100%;
  padding: 12px 12px 12px 40px; /* 아이콘 공간 확보 */
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 1rem;
  transition: all 0.2s;
  background-color: #fff;
}
.search-input:focus {
  border-color: #3b82f6;
  outline: none;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}
.dropdown-list {
  position: absolute;
  top: 100%;
  left: 0;
  width: 100%;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  max-height: 240px;
  overflow-y: auto;
  z-index: 50;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
  margin-top: 6px;
}
.dropdown-item {
  padding: 12px 16px;
  cursor: pointer;
  border-bottom: 1px solid #f1f5f9;
  transition: background-color 0.15s;
}
.dropdown-item:hover {
  background-color: #f8fafc;
}
.selected-card {
  margin-top: 16px;
  padding: 20px;
  background-color: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
  animation: slideDown 0.3s ease-out;
}
.btn-primary {
  background-color: #2563eb;
  color: white;
  padding: 8px 16px;
  border-radius: 6px;
  font-weight: 500;
  font-size: 0.9rem;
}
.btn-primary:hover { background-color: #1d4ed8; }

.btn-secondary {
  background-color: #64748b;
  color: white;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.85rem;
}
.btn-secondary:hover { background-color: #475569; }

.action-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

@keyframes slideDown {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>