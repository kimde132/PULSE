import { defineStore } from "pinia"
import { computed, ref } from "vue"
import axios from "axios"
import { useCounterStore } from "@/stores/counter"

export const useStockStore = defineStore("stock", () => {
  // ---------- state ----------
  const counterStore = useCounterStore()
  const portfolio = ref([])
  const API_URL = 'http://127.0.0.1:8000'
  const marketRows = ref([])
  const displayedRows = ref([])
  const itemsPerPage = 10
  const currentPage = ref(1)

    const summary = ref({
      marketTemperature: 50,
      changePct: 0,
      up: 0,
      down: 0,
      flat: 0,
    })

  const chartData = ref([])
  const youtubeVideos = ref([])
  const newsList = ref([])
  const communityComments = ref([])
  const stockAnalysis = ref(null)
  const isAnalyzing = ref(false)
  const isLoading = ref(false)
  const error = ref(null)
  const lastUpdateTime = ref(null)

  // ---------- actions (데이터 가져오기) ----------

  const fetchStockChart = async (code) => {
    try {
      const res = await axios.get(`${API_URL}/api/stocks/${code}/chart/`)
      chartData.value = res.data.reverse()
    } catch (e) {
      console.error(e)
      chartData.value = []
    }
  }

  const fetchStockYoutube = async (code) => {
    try {
      const res = await axios.get(`${API_URL}/api/youtube/${code}/`)
      // 데이터가 있으면 앞에서부터 20개만 자름
      if (res.data && Array.isArray(res.data)) {
        youtubeVideos.value = res.data.slice(0, 6) 
      } else {
        youtubeVideos.value = []
      }
    } catch (e) {
      console.error(e)
      youtubeVideos.value = []
    }
  }

  const fetchStockNews = async (code) => {
    try {
      // 백엔드 URL이 /api/stocks/<code/news/ 라고 가정
      const res = await axios.get(`${API_URL}/api/stocks/${code}/news/`)
      
      // 백엔드 응답 구조가 { items: [...] } 형태라면 res.data.items
      // 만약 바로 리스트라면 res.data
      newsList.value = res.data.items || res.data || []
    } catch (e) {
      console.error(e)
      newsList.value = []
    }
  }

  const fetchStockComments = async (code) => {
    try {
      const res = await axios.get(`${API_URL}/api/stocks/${code}/comments/`)
      communityComments.value = res.data.comments || []
    } catch (e) {
      console.error(e)
      communityComments.value = []
    }
  }

  const fetchStockAnalysis = async (stockData) => {
    isAnalyzing.value = true
    try {
      const res = await axios.post(`${API_URL}/api/portfolio/analyze-stock/`, stockData)
      if (res.data.success) {
        stockAnalysis.value = res.data.analysis
      } else {
        stockAnalysis.value = res.data.error || '분석을 불러오는데 실패했습니다.'
      }
    } catch (e) {
      console.error('종목 분석 실패:', e)
      stockAnalysis.value = '분석을 불러오는데 실패했습니다.'
    } finally {
      isAnalyzing.value = false
    }
  }

  // 1. 종목 검색
  const searchStocks = function (keyword) {
    return axios({
      method: 'get',
      url: `${API_URL}/api/stocks/search/`,
      params: { q: keyword }
    })
  }

  // [수정됨] 2. 보유 종목 등록 (이전 addPortfolio와 addPortfolio2를 하나로 통합)
  // 등록 후 목록을 다시 불러오도록(getPortfolio) 처리함
  const addPortfolio = async (stockData) => {
    // 토큰이 없으면 경고
    if (!counterStore.token) {
      alert("로그인이 필요합니다.")
      return
    }

    try {
      await axios.post(`${API_URL}/api/stocks/portfolio/`, stockData, {
        headers: { Authorization: `Token ${counterStore.token}` }
      })
      
      // 등록 성공 시 포트폴리오 목록 갱신
      await getPortfolio() 
      alert('포트폴리오에 추가되었습니다.')
      
    } catch (err) {
      console.error('추가 실패:', err)
      alert('추가에 실패했습니다.')
    }
  }

  // 3. 관심 종목 등록
  const addWatchlist = function (payload) {
    return axios({
      method: 'post',
      url: `${API_URL}/api/stocks/watchlist/`,
      data: payload,
      headers: {
        Authorization: `Token ${counterStore.token}`
      }
    })
  }

  // 4. 시장 현황 가져오기
  const fetchMarketOverview = async () => {
    isLoading.value = true
    error.value = null
    try {
      const response = await axios.get(`${API_URL}/api/stocks/home/`)
      const data = response.data

      marketRows.value = data.map(item => ({
        name: item.stock_name,
        code: item.stock_id,
        price: item.price,
        changePct: item.change_rate,
        volume: item.volume,
        trend: item.trend || [],
        sentiment: 50, 
        summary: "",
        sentiment_score: item.sentiment_score !== undefined ? item.sentiment_score : 50,
        industry: item.industry || '기타',
      }))

      // 초기 표시할 항목 설정
      currentPage.value = 1
      displayedRows.value = marketRows.value.slice(0, itemsPerPage)

      // 업데이트 시간 저장
      lastUpdateTime.value = new Date()

      // 마켓 온도 데이터 가져오기
      await fetchMarketTemperature()

    } catch (e) {
      console.error(e)
      error.value = e
    } finally {
      isLoading.value = false
    }
  }

  // 4-1. 마켓 온도 데이터 가져오기
  const fetchMarketTemperature = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/market/temperature/`)
      const data = response.data
      
      summary.value = {
        marketTemperature: data.market_temperature || 50,
        changePct: data.delta_pct || 0,
        up: data.counts?.positive || 0,
        down: data.counts?.negative || 0,
        flat: data.counts?.neutral || 0,
      }
    } catch (e) {
      console.error('마켓 온도 데이터 가져오기 실패:', e)
      // 실패해도 기본값 유지
    }
  }

  // ---------- 포트폴리오 관련 Actions & Getters ----------

  // 5. [Action] 포트폴리오 목록 가져오기
  const getPortfolio = async () => {
    if (!counterStore.token) return; // 토큰 없으면 실행 안함

    try {
      const res = await axios.get(`${API_URL}/api/stocks/portfolio/`, {
        headers: { Authorization: `Token ${counterStore.token}` }
      })
      portfolio.value = res.data
    } catch (err) {
      console.error('포트폴리오 로드 실패:', err)
    }
  }

  // 6. [Action] 포트폴리오 수정
  const updatePortfolio = async (id, newQuantity) => {
    try {
      await axios.put(`${API_URL}/api/stocks/portfolio/${id}/`, 
        { quantity: newQuantity },
        { headers: { Authorization: `Token ${counterStore.token}` } }
      )
      await getPortfolio() // 수정 후 갱신
      alert('수정되었습니다.')
    } catch (err) {
      console.error('수정 실패:', err)
    }
  }

  // 7. [Action] 포트폴리오 삭제 (NEW)
  const deletePortfolio = async (id) => {
    const counterStore = useCounterStore()
    if (!confirm('정말 이 종목을 삭제하시겠습니까?')) return

    try {
      await axios.delete(`${API_URL}/api/stocks/portfolio/${id}/`, {
        headers: { Authorization: `Token ${counterStore.token}` }
      })
      await getPortfolio() // 삭제 후 목록 갱신
      alert('삭제되었습니다.')
    } catch (err) {
      console.error('삭제 실패:', err)
      alert('삭제에 실패했습니다.')
    }
  }

  // 7. [Getter] 총 자산 계산
  const totalAsset = computed(() => {
    return portfolio.value.reduce((sum, item) => {
      const price = item.current_price || 0 
      return sum + (price * item.quantity)
    }, 0)
  })

  // 8. [Getter] 업종별 차트 데이터
  const sectorData = computed(() => {
    const sectorMap = {}

    portfolio.value.forEach(item => {
      const sector = item.sector || '기타'
      const value = (item.current_price || 0) * item.quantity
      
      if (sectorMap[sector]) {
        sectorMap[sector] += value
      } else {
        sectorMap[sector] = value
      }
    })

    return {
      labels: Object.keys(sectorMap),
      datasets: [
        {
          backgroundColor: ['#41B883', '#E46651', '#00D8FF', '#DD1B16', '#F7C600'],
          data: Object.values(sectorMap)
        }
      ]
    }
  })

  // ---------- 기타 Getters ----------
  const hotItems = computed(() => {
    if (marketRows.value.length === 0) return []
    return [...marketRows.value]
      .sort((a, b) => b.volume - a.volume)
      .slice(0, 3)
      .map((row) => ({
        name: row.name,
        code: row.code,
        score: row.sentiment_score,
        summary: row.summary,
        volume: row.volume,
      }))
  })

  const findByCode = (code) => marketRows.value.find((r) => r.code === code) || null
  const getMedia = (code) => mediaByCode.value[code] ?? { youtube: [], news: [] }

  // ---------- Helpers ----------
  const formatKRW = (n) => `${Number(n).toLocaleString("ko-KR")}원`
  const formatVolume = (n) => `${Number(n).toLocaleString("ko-KR")}주`

  // 무한 스크롤 함수
  const loadMoreRows = () => {
    const totalItems = marketRows.value.length
    const currentItems = displayedRows.value.length
    
    if (currentItems < totalItems) {
      currentPage.value += 1
      const nextItems = marketRows.value.slice(0, currentPage.value * itemsPerPage)
      displayedRows.value = nextItems
    }
  }

  const hasMoreRows = computed(() => {
    return displayedRows.value.length < marketRows.value.length
  })

  return {
    // state
    marketRows,
    summary,
    isLoading,
    error,
    chartData,
    youtubeVideos,
    portfolio, // 포트폴리오 state
    lastUpdateTime, // 마지막 업데이트 시간

    // actions
    fetchMarketOverview,
    fetchStockChart,
    fetchStockYoutube,
    searchStocks,
    addPortfolio, // 하나로 통합된 함수
    addWatchlist,
    getPortfolio, // 포트폴리오 불러오기
    updatePortfolio, // 포트폴리오 수정
    deletePortfolio,
    fetchStockNews,
    fetchStockComments,
    fetchStockAnalysis,
    newsList,
    communityComments,
    stockAnalysis,
    isAnalyzing,

    // computed
    hotItems,
    findByCode,
    getMedia,
    totalAsset, // 총 자산
    sectorData, // 차트 데이터

    // helpers
    formatKRW,
    formatVolume,

    // 무한 스크롤 관련
    displayedRows,
    loadMoreRows,
    hasMoreRows,
  }
})