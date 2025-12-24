import { defineStore } from "pinia"
import { computed, ref } from "vue"
import axios from "axios"
import { useCounterStore } from "@/stores/counter"

export const useStockStore = defineStore("stock", () => {
  // ---------- state (mock) ----------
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

  const isLoading = ref(false)
  const error = ref(null)

  const fetchStockChart = async (code) => {
    try {
      const res = await axios.get(`http://127.0.0.1:8000/api/stocks/${code}/chart/`)
      // 백엔드에서 최신순(-date)으로 줬으므로, 차트는 과거->현재여야 하니 reverse()
      chartData.value = res.data.reverse()
    } catch (e) {
      console.error(e)
      chartData.value = []
    }
  }

  const fetchStockYoutube = async (code) => {
    try {
      const res = await axios.get(`http://127.0.0.1:8000/api/youtube/${code}/`)
      youtubeVideos.value = res.data
    } catch (e) {
      console.error(e)
      youtubeVideos.value = []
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

  // 2. 보유 종목 등록
  const addPortfolio = function (payload) {
    return axios({
      method: 'post',
      url: `${API_URL}/api/stocks/portfolio/`,
      data: payload,
      headers: {
        Authorization: `Token ${counterStore.token}` // 헤더에 토큰 실어서 보냄
      }
    })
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


  // ---------- computed (getters) ----------
  // 기존 로직 유지하되, 데이터가 없을 때 안전하게 처리
  const hotItems = computed(() => {
    if (marketRows.value.length === 0) return []
    
    return [...marketRows.value]
      .sort((a, b) => b.volume - a.volume) // [변경] 정렬 기준: 거래량
      .slice(0, 3)
      .map((row) => ({
        name: row.name,
        code: row.code,
        score: Math.min(9.9, Math.max(0, row.sentiment / 10)),
        summary: row.summary,
        volume: row.volume, // [변경] comments -> volume 전달
      }))
  })

  const findByCode = (code) => marketRows.value.find((r) => r.code === code) || null
  const getMedia = (code) => {
    return mediaByCode.value[code] ?? { youtube: [], news: [] }
  }


  // ---------- actions ----------
  const fetchMarketOverview = async () => {
    isLoading.value = true
    error.value = null
    try {
      // 1. Django API 호출 (포트 번호 8000 확인)
      const response = await axios.get('http://127.0.0.1:8000/api/stocks/home/')
      const data = response.data

      // 2. 백엔드 데이터를 프론트엔드 형식으로 매핑(변환)
      // Backend: stock_name, stock_id, price, change_rate
      // Frontend: name, code, price, changePct, comments, sentiment, summary
      marketRows.value = data.map(item => ({
        name: item.stock_name,
        code: item.stock_id,
        price: item.price,
        changePct: item.change_rate,
        volume: item.volume,
        trend: item.trend || [],
        
        // --- 아래는 아직 DB에 없는 데이터 (기본값 처리) ---
        sentiment: 50, // 감정 점수 (중립 50으로 임시 설정)
        summary: "데이터 수집 중입니다.", // 요약 텍스트
      }))

    } catch (e) {
      console.error(e)
      error.value = e
    } finally {
      isLoading.value = false
    }
  }

  // 포트폴리오
  // 1. [Getter] 총 자산 계산 (보유수량 * 현재가)
  const totalAsset = computed(() => {
    return portfolio.value.reduce((sum, item) => {
      // current_price가 없다면 0으로 처리 (API 데이터 구조에 맞춰 수정 필요)
      const price = item.current_price || 0 
      return sum + (price * item.quantity)
    }, 0)
  })

  // 2. [Getter] 업종별 비율 데이터 (Chart.js용 포맷)
  const sectorData = computed(() => {
    const sectorMap = {}

    portfolio.value.forEach(item => {
      const sector = item.sector || '기타' // 업종 정보가 없으면 '기타'
      const value = (item.current_price || 0) * item.quantity
      
      if (sectorMap[sector]) {
        sectorMap[sector] += value
      } else {
        sectorMap[sector] = value
      }
    })

    // 차트에 들어갈 라벨(업종명)과 데이터(금액) 추출
    return {
      labels: Object.keys(sectorMap),
      datasets: [
        {
          backgroundColor: ['#41B883', '#E46651', '#00D8FF', '#DD1B16', '#F7C600'], // 색상 배열
          data: Object.values(sectorMap)
        }
      ]
    }
  })

  // 3. [Action] 포트폴리오 목록 가져오기
  const getPortfolio = async () => {
    const counterStore = useCounterStore()
    try {
      const res = await axios.get(`${API_URL}/api/stocks/portfolio/`, {
        headers: { Authorization: `Token ${counterStore.token}` }
      })
      portfolio.value = res.data
    } catch (err) {
      console.error('포트폴리오 로드 실패:', err)
    }
  }

  // 4. [Action] 포트폴리오 수정 (수량 변경 등)
  const updatePortfolio = async (id, newQuantity) => {
    const counterStore = useCounterStore()
    try {
      await axios.put(`${API_URL}/api/stocks/portfolio/${id}/`, 
        { quantity: newQuantity },
        { headers: { Authorization: `Token ${counterStore.token}` } }
      )
      await getPortfolio() // 수정 후 목록 갱신
      alert('수정되었습니다.')
    } catch (err) {
      console.error('수정 실패:', err)
    }
  }

  // 5. [Action] 포트폴리오 추가 (이미 구현하신 부분과 연결)
  const addPortfolio = async (stockData) => {
    const counterStore = useCounterStore()
    try {
      await axios.post(`${API_URL}/api/stocks/portfolio/`, stockData, {
        headers: { Authorization: `Token ${counterStore.token}` }
      })
      await getPortfolio() // 추가 후 목록 갱신
      alert('추가되었습니다.')
    } catch (err) {
      console.error('추가 실패:', err)
    }
  }
  

  // ---------- helpers (optional) ----------
  const formatKRW = (n) => `${Number(n).toLocaleString("ko-KR")}원`
  const formatVolume = (n) => `${Number(n).toLocaleString("ko-KR")}주`



  return {
    // state
    marketRows,
    summary,
    isLoading,
    error,

    // computed
    hotItems,
    findByCode,
    getMedia,

    // actions
    fetchMarketOverview,

    // helpers
    formatKRW,
    formatVolume,

    chartData,
    youtubeVideos,
    fetchStockChart,
    fetchStockYoutube,

    searchStocks,
    addPortfolio,
    addWatchlist,

    portfolio,
    totalAsset,
    sectorData,
    getPortfolio,
    updatePortfolio,
    addPortfolio,
    
  }
})
