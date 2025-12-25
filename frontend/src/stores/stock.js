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

  const summary = ref({
    changePct: 17.09,
    up: 128,
    down: 74,
    flat: 22,
  })

  const chartData = ref([])
  const youtubeVideos = ref([])
  const newsList = ref([])
  const isLoading = ref(false)
  const error = ref(null)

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
        summary: "데이터 수집 중입니다.",
        sentiment_score: item.sentiment_score !== undefined ? item.sentiment_score : 50,
      }))

    } catch (e) {
      console.error(e)
      error.value = e
    } finally {
      isLoading.value = false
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

  return {
    // state
    marketRows,
    summary,
    isLoading,
    error,
    chartData,
    youtubeVideos,
    portfolio, // 포트폴리오 state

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
    newsList, 
    fetchStockNews,

    // computed
    hotItems,
    findByCode,
    getMedia,
    totalAsset, // 총 자산
    sectorData, // 차트 데이터

    // helpers
    formatKRW,
    formatVolume,
  }
})