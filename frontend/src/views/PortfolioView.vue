<template>
  <div class="min-h-[calc(100vh-56px)] bg-gradient-to-b from-slate-50 to-white">
    <div class="mx-auto max-w-6xl px-6 py-10">
      <div class="mb-6 flex items-center gap-4">
        <h1 class="text-3xl font-extrabold text-slate-900">내 자산 <span class="text-slate-400">'디테일</span></h1>
      </div>

      <div class="grid grid-cols-12 gap-6">
        <div class="col-span-12 lg:col-span-4">
          <PortfolioProfileCard
            :user="p.user"
            :totalAssetText="p.totalAssetText"
          >
            <div class="mt-8">
              <PortfolioDonutChart :allocation="p.allocation" />
            </div>
          </PortfolioProfileCard>
        </div>

        <div class="col-span-12 lg:col-span-8 space-y-6">
          <PortfolioRecommendationCard :rec="p.recommendation" />
          <PortfolioHoldingsGuideCard :guide="p.guide" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from "vue"
import { useStockStore } from "@/stores/stock"
import { useCounterStore } from "@/stores/counter"

// 컴포넌트 import
import PortfolioProfileCard from "@/components/portfolio/PortfolioProfileCard.vue"
import PortfolioDonutChart from "@/components/portfolio/PortfolioDonutChart.vue"
import PortfolioRecommendationCard from "@/components/portfolio/PortfolioRecommendationCard.vue"
import PortfolioHoldingsGuideCard from "@/components/portfolio/PortfolioHoldingsGuideCard.vue"

const stockStore = useStockStore()
const counterStore = useCounterStore()

// 1. 화면 켜질 때 포트폴리오 데이터 최신화
onMounted(() => {
  stockStore.getPortfolio()
})

// 2. 통합 데이터 객체 (p) 생성
const p = computed(() => {
  // (A) 사용자 정보 가공
  const username = counterStore.user?.username || 'Guest' 
  // ↑ counterStore에 user정보가 없으면 Guest (로그인 시 저장된 이름 사용)
  
  const userObj = {
    name: username,
    subtitle: '내 포트폴리오 분석',
    avatarLetter: username.charAt(0).toUpperCase()
  }

  // (B) 총 자산 텍스트 계산
  // stockStore에 이미 totalAsset getter가 있다면 그것을 사용, 없다면 여기서 직접 계산
  const totalValue = stockStore.portfolio.reduce((sum, item) => {
    const price = item.current_price || item.price || 0
    return sum + (price * item.quantity)
  }, 0)
  
  const totalAssetText = `${totalValue.toLocaleString()}원`


  // (C) 도넛 차트용 업종 비율(%) 계산 로직
  let allocationData = []
  
  if (totalValue > 0) {
    const sectorMap = {}
    
    // 1. 업종별 금액 합계 구하기
    stockStore.portfolio.forEach(item => {
      // 업종 데이터가 없으면 '기타'로 분류
      const sector = item.sector || '기타' 
      const amount = (item.current_price || item.price || 0) * item.quantity
      
      sectorMap[sector] = (sectorMap[sector] || 0) + amount
    })

    // 2. 백분율 변환 및 포맷팅
    allocationData = Object.keys(sectorMap).map(key => {
      const val = sectorMap[key]
      const percent = Math.round((val / totalValue) * 100) // 소수점 반올림
      return {
        label: key,
        value: percent
      }
    })

    // 3. 비중 높은 순으로 정렬
    allocationData.sort((a, b) => b.value - a.value)
  } else {
    // 자산이 0원일 경우 빈 차트 대신 기본값 표시
    allocationData = [{ label: '데이터 없음', value: 0 }]
  }


  // (D) 최종 반환 객체
  return {
    user: userObj,
    totalAssetText: totalAssetText,
    allocation: allocationData,
    
    // --- 아래는 건드리지 않은 Mock Data ---
    recommendation: {
      title: "반도체 섹터 비중이 높으시네요!",
      stockName: "삼성전자",
      reason: "최근 외국인 순매수 유입 증가"
    },
    guide: {
      status: "관찰 유지",
      desc: "변동성이 낮아 안정적인 상태입니다."
    }
  }
})
</script>