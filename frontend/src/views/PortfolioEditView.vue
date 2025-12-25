<template>
  <div class="min-h-[calc(100vh-56px)] bg-slate-50 py-10 px-4">
    <div class="mx-auto max-w-2xl">
      
      <div class="mb-8 text-center">
        <h1 class="text-3xl font-extrabold text-slate-900">포트폴리오 관리</h1>
        <p class="mt-2 text-slate-500">종목을 검색해서 추가하거나, 보유 수량을 수정하세요.</p>
      </div>

      <div class="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 mb-8">
        <h2 class="text-lg font-bold text-slate-800 mb-4">새 종목 추가하기</h2>
        
        <div class="relative mb-4">
          <input 
            type="text" 
            v-model="searchKeyword"
            @keyup.enter="handleSearch"
            placeholder="종목명 또는 코드 검색 (예: 삼성전자)"
            class="w-full rounded-xl border-slate-200 bg-slate-50 py-3 pl-4 pr-12 text-sm focus:border-blue-500 focus:ring-blue-500"
          />
          <button 
            @click="handleSearch"
            class="absolute right-2 top-2 rounded-lg bg-blue-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-blue-700"
          >
            검색
          </button>
        </div>

        <ul v-if="searchResults.length > 0" class="mb-4 max-h-60 overflow-y-auto rounded-xl border border-slate-100 divide-y divide-slate-100">
          <li v-for="stock in searchResults" :key="stock.stock_id" class="flex items-center justify-between p-3 hover:bg-slate-50">
            <div>
              <div class="font-bold text-slate-900">{{ stock.stock_name }}</div>
              <div class="text-xs text-slate-400">{{ stock.stock_id }} | {{ stock.industry }}</div>
            </div>
            <div class="flex items-center gap-2">
              <input 
                type="number" 
                v-model="stock.addQty" 
                placeholder="수량" 
                class="w-16 rounded border-slate-200 py-1 px-2 text-sm text-center"
              />
              <button 
                @click="onAdd(stock)"
                class="rounded bg-blue-100 px-3 py-1 text-xs font-bold text-blue-600 hover:bg-blue-200"
              >
                추가
              </button>
            </div>
          </li>
        </ul>
        <div v-if="searched && searchResults.length === 0" class="text-center text-sm text-slate-400 py-4">
          검색 결과가 없습니다.
        </div>
      </div>


      <div class="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-lg font-bold text-slate-800">보유 종목 현황</h2>
          <span class="text-xs text-slate-500">총 {{ stockStore.portfolio.length }}개 종목</span>
        </div>

        <ul class="space-y-4">
          <li v-for="item in stockStore.portfolio" :key="item.id" class="flex items-center justify-between p-4 rounded-xl bg-slate-50 border border-slate-100">
            
            <div class="flex-1">
              <div class="font-bold text-slate-900">{{ item.stock_name }}</div>
              <div class="flex items-center gap-2 mt-1">
                <span class="text-xs text-slate-500">{{ item.stock_code }}</span>
                <span class="text-[10px] px-1.5 py-0.5 rounded bg-white border border-slate-200 text-slate-400">{{ item.sector }}</span>
              </div>
            </div>

            <div class="flex items-center gap-3">
              <div class="flex items-center gap-1">
                <span class="text-xs text-slate-400">수량:</span>
                <input 
                  type="number" 
                  :value="item.quantity" 
                  @input="e => item.editQty = e.target.value"
                  class="w-16 rounded border-slate-200 py-1.5 px-2 text-sm font-bold text-center focus:border-blue-500"
                />
              </div>

              <button 
                @click="onUpdate(item)"
                class="rounded-lg bg-slate-200 p-2 text-slate-600 hover:bg-slate-300 transition"
                title="수량 수정 저장"
              >
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>
              </button>

              <button 
                @click="onDelete(item.id)"
                class="rounded-lg bg-rose-100 p-2 text-rose-600 hover:bg-rose-200 transition"
                title="종목 삭제"
              >
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/></svg>
              </button>
            </div>
          </li>
          
          <li v-if="stockStore.portfolio.length === 0" class="text-center text-sm text-slate-400 py-6">
            보유한 종목이 없습니다.
          </li>
        </ul>

        <div class="mt-8 flex justify-end">
          <button 
            @click="onComplete"
            class="rounded-xl bg-slate-900 px-6 py-3 text-sm font-bold text-white hover:bg-slate-800 transition"
          >
            편집 완료
          </button>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router' // [1] 라우터 임포트
import { useStockStore } from '@/stores/stock'

const stockStore = useStockStore()
const router = useRouter() // [2] 라우터 사용 설정

const searchKeyword = ref('')
const searchResults = ref([])
const searched = ref(false)

// 초기 데이터 로드
onMounted(() => {
  stockStore.getPortfolio()
})

// [3] 편집 완료 버튼 동작 함수
const onComplete = () => {
  // 'Portfolio'라는 이름의 라우트로 이동
  // (router/index.js에 name: 'Portfolio'가 정의되어 있어야 합니다)
  router.push({ name: 'portfolio' })
}

// 1. 검색 핸들러
const handleSearch = async () => {
  if (!searchKeyword.value.trim()) return
  try {
    const res = await stockStore.searchStocks(searchKeyword.value)
    searchResults.value = res.data.map(s => ({ ...s, addQty: 1 }))
    searched.value = true
  } catch (err) {
    console.error(err)
  }
}

// 2. 추가 핸들러
const onAdd = async (stock) => {
  if (stock.addQty < 1) return alert('1주 이상 입력해주세요.')
  
  await stockStore.addPortfolio({
    stock_id: stock.stock_id,
    quantity: stock.addQty
  })
  
  searchKeyword.value = ''
  searchResults.value = []
  searched.value = false
}

// 3. 수정 핸들러
const onUpdate = async (item) => {
  const newQty = item.editQty !== undefined ? item.editQty : item.quantity
  if (newQty < 1) return alert('수량은 1개 이상이어야 합니다.')
  await stockStore.updatePortfolio(item.id, newQty)
}

// 4. 삭제 핸들러
const onDelete = async (id) => {
  await stockStore.deletePortfolio(id)
}
</script>