<template>
  <div class="min-h-[calc(100vh-56px)] bg-gradient-to-br from-blue-50 via-white to-blue-50">
    <div class="mx-auto max-w-7xl px-6 py-10">
      <!-- Header Section -->
      <div class="mb-8">
        <div class="flex items-center justify-between">
          <div>
            <h1 class="text-3xl font-bold tracking-tight text-gray-900">
              내 <span class="text-blue-600">포트폴리오</span>
            </h1>
            <p class="mt-2 text-sm text-gray-600">
              보유 종목의 시장 감정 분석과 자산 배분을 확인하세요
            </p>
          </div>
          <div class="hidden items-center gap-2 rounded-lg bg-white px-4 py-2 shadow-sm md:flex">
            <svg class="h-5 w-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span class="text-sm font-semibold text-gray-700">자동 분석</span>
          </div>
        </div>
      </div>

      <div class="grid grid-cols-12 gap-6">
        <div class="col-span-12 lg:col-span-4">
          <PortfolioProfileCard
            :user="p.user"
            :totalAssetText="p.totalAssetText"
          >
            <div class="mt-8 flex justify-center">
              <PortfolioDonutChart :allocation="p.allocation" :colors="p.chartColors" />
            </div>

            <div class="mt-10 space-y-6">
              <div class="flex items-center gap-3 mb-4">
                <div class="h-1 w-8 bg-blue-600 rounded-full"></div>
                <h3 class="text-lg font-bold text-gray-900">
                  보유 종목 상세
                </h3>
              </div>

              <div v-for="group in p.holdings" :key="group.name" class="border-b border-gray-100 pb-6 last:border-0">
                
                <div class="flex items-center justify-between mb-4 px-2">
                  <div class="flex items-center gap-3">
                    <span class="h-3 w-3 rounded-full shadow-sm" :style="{ backgroundColor: group.color }"></span>
                    <span class="font-bold text-gray-900">{{ group.name }}</span>
                  </div>
                  <span class="rounded-lg bg-blue-50 px-3 py-1 text-sm font-bold text-blue-700">{{ group.percent }}%</span>
                </div>

                <div class="space-y-2 pl-5">
                  <div v-for="stock in group.stocks" :key="stock.id" 
                       @click="goDetail(stock.stock_code)"
                       class="group flex items-center justify-between rounded-lg border border-gray-100 bg-white p-4 shadow-sm transition-all hover:border-blue-300 hover:shadow-md hover:-translate-y-0.5 cursor-pointer"
                  >
                    
                    <div class="flex-1">
                      <div class="font-bold text-gray-900 text-sm group-hover:text-blue-600 transition-colors mb-1">
                        {{ stock.stock_name }}
                      </div>
                      <div class="text-xs font-medium text-gray-500">{{ stock.quantity }}주 보유</div>
                    </div>

                    <div class="text-right ml-4">
                      <div class="font-bold text-gray-900 text-sm mb-1">
                        {{ stock.totalValue.toLocaleString() }}원
                      </div>
                      <div class="flex items-center justify-end gap-2">
                        <span class="text-xs font-medium text-gray-400">
                          {{ stock.current_price.toLocaleString() }}원
                        </span>
                        <span 
                          class="inline-flex h-6 items-center justify-center rounded-full px-2 text-[10px] font-bold text-white shadow-sm"
                          :class="getScoreColor(stock.sentiment_score)"
                        >
                          {{ stock.sentiment_score }}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              
              <div v-if="p.holdings.length === 0" class="text-center py-12 bg-gradient-to-br from-gray-50 to-white rounded-xl border-2 border-dashed border-gray-200">
                <svg class="mx-auto h-12 w-12 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
                </svg>
                <p class="text-sm font-medium text-gray-500 mb-3">보유한 종목이 없습니다.</p>
                <button @click="$router.push({name: 'StockSearch'})" class="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-xs font-bold text-white hover:bg-blue-700 transition-colors shadow-sm">
                  <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
                  </svg>
                  종목 추가하러 가기
                </button>
              </div>

            </div>
          </PortfolioProfileCard>
        </div>

        <div class="col-span-12 lg:col-span-8 space-y-6">
          <PortfolioRecommendationCard :rec="p.recommendation" />
          <PortfolioAIAnalysis :portfolio-data="portfolioDataForAI" />
          <PortfolioAIChat :portfolio-data="portfolioDataForAI" />
          <PortfolioHoldingsGuideCard :guide="p.guide" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from "vue"
import { useRouter } from "vue-router" // 라우터 import
import { useStockStore } from "@/stores/stock"
import { useCounterStore } from "@/stores/counter"

// 컴포넌트 import
import PortfolioProfileCard from "@/components/portfolio/PortfolioProfileCard.vue"
import PortfolioDonutChart from "@/components/portfolio/PortfolioDonutChart.vue"
import PortfolioRecommendationCard from "@/components/portfolio/PortfolioRecommendationCard.vue"
import PortfolioHoldingsGuideCard from "@/components/portfolio/PortfolioHoldingsGuideCard.vue"
import PortfolioAIAnalysis from "@/components/portfolio/PortfolioAIAnalysis.vue"
import PortfolioAIChat from "@/components/portfolio/PortfolioAIChat.vue"

const stockStore = useStockStore()
const counterStore = useCounterStore()
const router = useRouter()

// 차트 및 업종 리스트에 사용할 색상 팔레트
const chartColors = [
  '#4E79A7', '#F28E2B', '#E15759', '#76B7B2', '#59A14F', 
  '#EDC948', '#B07AA1', '#FF9DA7', '#9C755F', '#BAB0AC'
]

onMounted(() => {
  stockStore.getPortfolio()
})

// 디테일 페이지 이동 함수
const goDetail = (code) => {
  // code가 유효한지 확인 (빈 값이면 이동 안 함)
  if (!code) {
    console.error("종목 코드가 없습니다.");
    return;
  }
  router.push(`/stocks/${code}`) 
}

// [Helper] 업종별 이모지 매핑
const getSectorEmoji = (sectorName) => {
  if (sectorName.includes('자동차') || sectorName.includes('운수')) return '🚗'
  if (sectorName.includes('반도체') || sectorName.includes('전자')) return '⚡'
  if (sectorName.includes('바이오') || sectorName.includes('제약') || sectorName.includes('헬스')) return '💊'
  if (sectorName.includes('IT') || sectorName.includes('소프트웨어')) return '💻'
  if (sectorName.includes('금융') || sectorName.includes('은행')) return '💰'
  if (sectorName.includes('화학') || sectorName.includes('에너지')) return '🧪'
  return '📈' // 기본값
}

const p = computed(() => {
  const username = counterStore.user?.username || 'Guest'
  
  const userObj = {
    name: username, 
    subtitle: '내 포트폴리오 분석',
    avatarLetter: username.charAt(0).toUpperCase() 
  }

  // 1. 포트폴리오 리스트 가공
  const portfolioList = stockStore.portfolio.map(item => {
    const price = item.current_price || item.price || 0
    const total = price * item.quantity
    const score = item.sentiment_score !== undefined ? item.sentiment_score : 50

    return {
      ...item,
      current_price: price,
      totalValue: total,
      sentiment_score: score
    }
  })

  const totalValueSum = portfolioList.reduce((sum, item) => sum + item.totalValue, 0)
  const totalAssetText = `${totalValueSum.toLocaleString()}원`

  // 2. 업종별 그룹화
  const groups = {}
  portfolioList.forEach(item => {
    const sector = item.sector || '기타'
    if (!groups[sector]) {
      groups[sector] = {
        name: sector,
        sectorTotal: 0,
        percent: 0,
        stocks: [],
        color: ''
      }
    }
    groups[sector].stocks.push(item)
    groups[sector].sectorTotal += item.totalValue
  })

  // 리스트로 변환 및 정렬
  const groupedList = Object.values(groups).map(g => {
    g.percent = totalValueSum > 0 ? Math.round((g.sectorTotal / totalValueSum) * 100) : 0
    // 그룹 내 종목은 '평가금액' 순 정렬
    g.stocks.sort((a, b) => b.totalValue - a.totalValue)
    return g
  })

  // '업종 비중'이 큰 순서대로 그룹 정렬
  groupedList.sort((a, b) => b.percent - a.percent)
  
  // 색상 할당
  groupedList.forEach((group, index) => {
    group.color = chartColors[index % chartColors.length]
  })

  // 차트 데이터
  const allocationData = groupedList.map(g => ({
    label: g.name,
    value: g.percent
  }))

  const finalAllocation = allocationData.length > 0 
    ? allocationData 
    : [{ label: '데이터 없음', value: 0 }]


  // ---------------------------------------------------------
  // [NEW] 맞춤 추천 로직 (비중 1위 섹터 -> 감정점수 1위 종목)
  // ---------------------------------------------------------
  let recData = {
    title: "아직 데이터가 부족해요!\n포트폴리오를 구성해보세요.",
    stockName: "-",
    tag: "분석 중",
    score: 0,
    reason: "보유 종목이 추가되면 분석이 시작됩니다."
  }

  if (groupedList.length > 0) {
    // 1. 가장 비중이 높은 섹터 (정렬되어 있으므로 0번째)
    const topSector = groupedList[0]
    
    // 2. 해당 섹터 내 종목 중 '감정 점수'가 가장 높은 종목 찾기
    // (기존 stocks는 금액순 정렬이므로, 잠시 복사해서 점수순 정렬)
    const bestStock = [...topSector.stocks].sort((a, b) => b.sentiment_score - a.sentiment_score)[0]

    if (bestStock) {
      const emoji = getSectorEmoji(topSector.name)
      recData = {
        title: `${emoji} ${topSector.name} 섹터에 관심이 많으시네요?\n지금 가장 핫한 종목은 ${bestStock.stock_name}입니다.`,
        stockName: bestStock.stock_name,
        tag: "섹터 내 최고 점수",
        score: bestStock.sentiment_score,
        reason: "보유 종목 중 시장 긍정 여론이 가장 우세합니다."
      }
    }
  }

  return {
    user: userObj,
    totalAssetText: totalAssetText,
    allocation: finalAllocation,
    holdings: groupedList,
    chartColors: chartColors,
    
    // 계산된 추천 데이터 연결
    recommendation: recData,
    
    guide: {
      status: "관찰 유지",
      desc: "감정 점수 변동폭이 작아 추세 확인 권장"
    }
  }
})

// AI 분석을 위한 포트폴리오 데이터 준비
const portfolioDataForAI = computed(() => {
  const holdings = stockStore.portfolio.map(item => {
    const price = item.current_price || item.price || 0
    const total = price * item.quantity
    const totalValueSum = stockStore.portfolio.reduce((sum, i) => {
      const p = i.current_price || i.price || 0
      return sum + (p * i.quantity)
    }, 0)
    const weight = totalValueSum > 0 ? (total / totalValueSum) * 100 : 0
    
    return {
      stock_name: item.stock_name,
      stock_code: item.stock_code,
      sector: item.sector || '기타',
      quantity: item.quantity,
      current_price: price,
      total_value: total,
      weight: weight,
      sentiment_score: item.sentiment_score !== undefined ? item.sentiment_score : 50
    }
  })
  
  const totalValue = holdings.reduce((sum, h) => sum + h.total_value, 0)
  
  return {
    total_value: totalValue,
    holdings: holdings
  }
})

// 감정 점수 색상 Helper
const getScoreColor = (score) => {
  if (score >= 70) return 'bg-red-500'
  if (score <= 30) return 'bg-blue-500'
  return 'bg-gray-400'
}
</script>