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
            <div class="mt-6 flex justify-center">
              <PortfolioDonutChart :allocation="p.allocation" :colors="p.chartColors" />
            </div>

            <div class="mt-10 space-y-6">
              <div class="flex items-center gap-3 mb-5">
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

                <div class="space-y-3 pl-5">
                  <div v-for="stock in group.stocks" :key="stock.id" 
                       @click="goDetail(stock.stock_code)"
                       class="group flex items-center justify-between rounded-lg border border-gray-100 bg-white p-4 shadow-sm transition-all hover:border-blue-300 hover:shadow-md hover:-translate-y-0.5 cursor-pointer"
                  >
                    
                    <div class="flex-1 min-w-0">
                      <div class="font-bold text-gray-900 text-base group-hover:text-blue-600 transition-colors mb-1 truncate">
                        {{ stock.stock_name }}
                      </div>
                      <div class="text-sm font-medium text-gray-500">{{ stock.quantity }}주 보유</div>
                    </div>

                    <div class="text-right ml-4 shrink-0">
                      <div class="font-bold text-gray-900 text-base mb-1 whitespace-nowrap">
                        {{ stock.totalValue.toLocaleString() }}원
                      </div>
                      <div class="flex items-center justify-end gap-2">
                        <span class="text-sm font-medium text-gray-400 whitespace-nowrap">
                          {{ stock.current_price.toLocaleString() }}원
                        </span>
                        <span 
                          class="inline-flex h-8 w-8 items-center justify-center rounded-full text-xs font-bold text-white shadow-md"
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
          <PortfolioHoldingsGuideCard :guide="p.guide" />
        </div>
      </div>

      <!-- 플로팅 AI 상담 버튼 -->
      <PortfolioAIChatFloating :portfolio-data="portfolioDataForAI" />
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
import PortfolioAIChatFloating from "@/components/portfolio/PortfolioAIChatFloating.vue"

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
  
  // 로그인 중인 아이디 그대로 사용
  const displayName = username !== 'Guest' ? username : '게스트'
  const avatarLetter = displayName.charAt(0).toUpperCase()
  
  const userObj = {
    name: displayName, 
    subtitle: '내 포트폴리오 분석',
    avatarLetter: avatarLetter
  }

  // 1. 포트폴리오 리스트 가공
  const portfolioList = stockStore.portfolio.map(item => {
    const price = item.current_price || item.price || 0
    const total = price * item.quantity
    const score = item.sentiment_score !== undefined ? item.sentiment_score : 50
    // stock 필드에서 stock_id 추출 (stock이 객체인 경우 또는 문자열인 경우)
    const stockCode = item.stock_id || item.stock?.stock_id || (typeof item.stock === 'string' ? item.stock : null) || item.stock_code || null

    return {
      ...item,
      current_price: price,
      totalValue: total,
      sentiment_score: score,
      stock_code: stockCode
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
  // [NEW] 맞춤 추천 로직 (비중 1위 섹터 -> 보유하지 않은 종목 중 감정점수 1위)
  // ---------------------------------------------------------
  let recData = {
    title: "아직 데이터가 부족해요!\n포트폴리오를 구성해보세요.",
    stockName: "-",
    tag: "분석 중",
    score: 0,
    reason: "보유 종목이 추가되면 분석이 시작됩니다."
  }

  if (groupedList.length > 0 && stockStore.marketRows.length > 0) {
    // 1. 가장 비중이 높은 섹터 (정렬되어 있으므로 0번째)
    const topSector = groupedList[0]
    
    // 2. 내가 보유한 종목 코드 목록
    const ownedStockCodes = new Set(portfolioList.map(item => item.stock_code).filter(Boolean))
    
    // 3. 해당 섹터의 모든 종목 중 내가 보유하지 않은 종목 필터링
    const sectorStocks = stockStore.marketRows.filter(stock => {
      return stock.industry === topSector.name && !ownedStockCodes.has(stock.code)
    })
    
    // 4. 감정 점수가 가장 높은 종목 찾기
    if (sectorStocks.length > 0) {
      const recommendedStock = [...sectorStocks].sort((a, b) => b.sentiment_score - a.sentiment_score)[0]
      
      if (recommendedStock) {
        const emoji = getSectorEmoji(topSector.name)
        const score = recommendedStock.sentiment_score || 50
        
        // 점수에 따른 추천 문구 및 이유 설정
        let titleText = ""
        let reasonText = ""
        
        if (score >= 70) {
          titleText = `지금 가장 핫한 종목은 ${recommendedStock.name}입니다.`
          reasonText = `${topSector.name} 섹터에서 시장 긍정 여론이 가장 우세한 종목입니다.`
        } else if (score <= 30) {
          titleText = `${recommendedStock.name}의 감정 점수를 확인해보세요.`
          reasonText = `${topSector.name} 섹터에서 감정 점수가 낮은 종목입니다. 신중한 검토가 필요합니다.`
        } else {
          titleText = `${recommendedStock.name}의 시장 여론을 확인해보세요.`
          reasonText = `${topSector.name} 섹터에서 감정 점수가 가장 높은 종목입니다.`
        }
        
        recData = {
          title: `${emoji} ${topSector.name} 섹터에 관심이 많으시네요?\n${titleText}`,
          stockName: recommendedStock.name,
          stockCode: recommendedStock.code,
          tag: "섹터 내 추천",
          score: score,
          reason: reasonText
        }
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
    
    guide: generateGuide(groupedList, portfolioList)
  }
})

// AI 분석을 위한 포트폴리오 데이터 준비
const portfolioDataForAI = computed(() => {
  // 실제 화면에 표시되는 데이터와 동일한 소스 사용
  const portfolioList = stockStore.portfolio.map(item => {
    const price = item.current_price || item.price || 0
    const total = price * item.quantity
    const score = item.sentiment_score !== undefined ? item.sentiment_score : 50
    const stockCode = item.stock_id || item.stock?.stock_id || (typeof item.stock === 'string' ? item.stock : null) || item.stock_code || null
    
    return {
      ...item,
      current_price: price,
      totalValue: total,
      sentiment_score: score,
      stock_code: stockCode
    }
  })
  
  const totalValueSum = portfolioList.reduce((sum, item) => sum + item.totalValue, 0)
  
  const holdings = portfolioList.map(item => {
    const weight = totalValueSum > 0 ? (item.totalValue / totalValueSum) * 100 : 0
    
    return {
      stock_name: item.stock_name || 'N/A',
      stock_id: item.stock_code || item.stock_id || null,
      sector: item.sector || '기타',
      quantity: item.quantity || 0,
      current_price: item.current_price || 0,
      total_value: item.totalValue || 0,
      weight: Math.round(weight * 10) / 10, // 소수점 1자리까지
      sentiment_score: item.sentiment_score || 50
    }
  })
  
  return {
    total_value: totalValueSum,
    holdings: holdings
  }
})

// 감정 점수 색상 Helper
const getScoreColor = (score) => {
  if (score >= 70) return 'bg-red-500'
  if (score <= 30) return 'bg-blue-500'
  return 'bg-gray-400'
}

// 포트폴리오 가이드 생성 함수
const generateGuide = (groupedList, portfolioList) => {
  if (portfolioList.length === 0) {
    return {
      status: "포트폴리오를 시작하세요",
      desc: "종목을 추가하여 포트폴리오를 구성해보세요",
      items: [
        {
          title: "1단계: 종목 추가",
          desc: "홈 화면에서 관심 있는 종목을 검색하고 포트폴리오에 추가하세요"
        },
        {
          title: "2단계: 분석 확인",
          desc: "추가한 종목의 AI 감정 점수와 시장 분석을 확인하세요"
        },
        {
          title: "3단계: 리밸런싱",
          desc: "AI 분석을 참고하여 포트폴리오를 최적화하세요"
        }
      ]
    }
  }

  // 평균 감정 점수 계산
  const avgScore = portfolioList.reduce((sum, item) => sum + item.sentiment_score, 0) / portfolioList.length
  
  // 업종 분산도 계산
  const sectorCount = groupedList.length
  const isDiversified = sectorCount >= 3
  
  // 최고/최저 점수 종목 찾기
  const sortedByScore = [...portfolioList].sort((a, b) => b.sentiment_score - a.sentiment_score)
  const highestScore = sortedByScore[0]
  const lowestScore = sortedByScore[sortedByScore.length - 1]

  let status = "관찰 유지"
  let desc = "포트폴리오가 안정적으로 관리되고 있습니다"
  const items = []

  // 감정 점수 기반 가이드
  if (avgScore >= 70) {
    status = "긍정적 시장 여론"
    desc = "보유 종목들의 시장 여론이 매우 긍정적입니다"
    items.push({
      title: "📈 상승 추세 유지",
      desc: "현재 포트폴리오의 평균 감정 점수가 높습니다. 수익 실현 시점을 고려해보세요"
    })
  } else if (avgScore <= 30) {
    status = "부정적 시장 여론"
    desc = "보유 종목들의 시장 여론이 부정적입니다"
    items.push({
      title: "⚠️ 리스크 관리 필요",
      desc: "평균 감정 점수가 낮습니다. 손절 기준을 설정하고 추가 하락에 대비하세요"
    })
  } else {
    status = "중립적 시장 여론"
    desc = "보유 종목들의 시장 여론이 중립적입니다"
    items.push({
      title: "📊 관찰 유지",
      desc: "현재 포트폴리오는 안정적입니다. 추가 정보를 확인하며 관찰하세요"
    })
  }

  // 업종 분산도 가이드
  if (!isDiversified && portfolioList.length > 1) {
    items.push({
      title: "🔄 업종 분산 권장",
      desc: `현재 ${sectorCount}개 업종에 집중되어 있습니다. 리스크 분산을 위해 다양한 업종을 고려해보세요`
    })
  } else if (isDiversified) {
    items.push({
      title: "✅ 좋은 분산도",
      desc: `${sectorCount}개 업종에 분산 투자되어 있어 리스크가 잘 분산되었습니다`
    })
  }

  // 최고/최저 점수 종목 가이드
  if (highestScore && highestScore.sentiment_score >= 70) {
    items.push({
      title: "⭐ 핫 종목",
      desc: `${highestScore.stock_name}의 감정 점수가 ${highestScore.sentiment_score}점으로 매우 높습니다. 상세 분석을 확인해보세요`
    })
  }

  if (lowestScore && lowestScore.sentiment_score <= 30 && portfolioList.length > 1) {
    items.push({
      title: "⚠️ 주의 종목",
      desc: `${lowestScore.stock_name}의 감정 점수가 ${lowestScore.sentiment_score}점으로 낮습니다. 재평가를 고려해보세요`
    })
  }

  // 포트폴리오 크기 가이드
  if (portfolioList.length === 1) {
    items.push({
      title: "📦 종목 추가 권장",
      desc: "단일 종목 투자는 리스크가 높습니다. 추가 종목을 고려해보세요"
    })
  }

  return {
    status,
    desc,
    items: items.slice(0, 4) // 최대 4개만 표시
  }
}
</script>