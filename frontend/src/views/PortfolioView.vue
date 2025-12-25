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
            <div class="mt-8 flex justify-center">
              <PortfolioDonutChart :allocation="p.allocation" :colors="p.chartColors" />
            </div>

            <div class="mt-10 space-y-6">
              <h3 class="text-lg font-bold text-slate-800 pl-1 border-l-4 border-slate-800 leading-none">
                보유 종목 상세
              </h3>

              <div v-for="group in p.holdings" :key="group.name" class="border-b border-slate-100 pb-4 last:border-0">
                
                <div class="flex items-center justify-between mb-3 px-1">
                  <div class="flex items-center gap-2">
                    <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: group.color }"></span>
                    <span class="font-bold text-slate-700">{{ group.name }}</span>
                  </div>
                  <span class="text-sm font-semibold text-slate-500">{{ group.percent }}%</span>
                </div>

                <div class="space-y-3 pl-2">
                  <div v-for="stock in group.stocks" :key="stock.id" 
                       @click="goDetail(stock.stock_code)"
                       class="flex items-center justify-between bg-slate-50 p-3 rounded-lg hover:bg-slate-100 transition duration-200 cursor-pointer group"
                  >
                    
                    <div>
                      <div class="font-bold text-slate-900 text-sm group-hover:text-blue-600 transition-colors">
                        {{ stock.stock_name }}
                      </div>
                      <div class="text-xs text-slate-500 mt-0.5">{{ stock.quantity }}주 보유</div>
                    </div>

                    <div class="text-right">
                      <div class="font-bold text-slate-900 text-sm">
                        {{ stock.totalValue.toLocaleString() }}원
                      </div>
                      <div class="flex items-center justify-end gap-2 mt-1">
                        <span class="text-xs text-slate-400">
                          {{ stock.current_price.toLocaleString() }}원
                        </span>
                        <span 
                          class="px-1.5 py-0.5 rounded text-[10px] font-bold border"
                          :class="getScoreColor(stock.sentiment_score)"
                        >
                          {{ stock.sentiment_score }}점
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              
              <div v-if="p.holdings.length === 0" class="text-center text-slate-400 py-10 bg-slate-50 rounded-xl border border-dashed border-slate-200">
                <p class="text-sm">보유한 종목이 없습니다.</p>
                <button @click="$router.push({name: 'StockSearch'})" class="mt-2 text-xs text-blue-600 font-bold hover:underline">
                  + 종목 추가하러 가기
                </button>
              </div>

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
import { useRouter } from "vue-router" // 라우터 import
import { useStockStore } from "@/stores/stock"
import { useCounterStore } from "@/stores/counter"

// 컴포넌트 import
import PortfolioProfileCard from "@/components/portfolio/PortfolioProfileCard.vue"
import PortfolioDonutChart from "@/components/portfolio/PortfolioDonutChart.vue"
import PortfolioRecommendationCard from "@/components/portfolio/PortfolioRecommendationCard.vue"
import PortfolioHoldingsGuideCard from "@/components/portfolio/PortfolioHoldingsGuideCard.vue"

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

// 감정 점수 색상 Helper
const getScoreColor = (score) => {
  if (score >= 70) return 'text-red-600 bg-red-50 border-red-100'
  if (score <= 30) return 'text-blue-600 bg-blue-50 border-blue-100'
  return 'text-slate-600 bg-slate-100 border-slate-200'
}
</script>