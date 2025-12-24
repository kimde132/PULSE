import { defineStore } from "pinia"
import { computed, ref } from "vue"
import axios from "axios"

export const useStockStore = defineStore("stock", () => {
  // ---------- state (mock) ----------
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

  // // ✅ 종목별 미디어 목업 데이터(나중에 API로 교체)
  // const mediaByCode = ref({
  //   "005930": {
  //     youtube: [
  //       { id: "yt-005930-1", title: "삼성전자 2% 급변? 투자자들이 주목하는 이유", channel: "머니채널", meta: "12분 · 1.2만 조회" },
  //       { id: "yt-005930-2", title: "삼성전자 단기/중기 시나리오 정리", channel: "주식연구소", meta: "19분 · 8천 조회" },
  //       { id: "yt-005930-3", title: "실적/수급 키워드로 보는 삼성전자", channel: "마켓브리핑", meta: "14분 · 9천 조회" },
  //     ],
  //     news: [
  //       { id: "n-005930-1", title: "삼성전자, 미국 수요 회복 기대감에 투자심리 개선", source: "연합뉴스", meta: "3시간 전" },
  //       { id: "n-005930-2", title: "삼성전자, 반도체 업황 반등 시그널… 관전 포인트는", source: "한국경제", meta: "5시간 전" },
  //       { id: "n-005930-3", title: "외국인 순매수 전환… 삼성전자 수급 변화 주목", source: "매일경제", meta: "1일 전" },
  //     ],
  //   },

  //   "005935": {
  //     youtube: [
  //       { id: "yt-005935-1", title: "삼성전자우, 우선주 프리미엄과 투자 포인트", channel: "주식연구소", meta: "11분 · 3천 조회" },
  //       { id: "yt-005935-2", title: "우선주 전략: 변동성 낮춘 포트폴리오 구성", channel: "머니채널", meta: "16분 · 2.1천 조회" },
  //     ],
  //     news: [
  //       { id: "n-005935-1", title: "우선주 투자, 배당/변동성 관점에서 다시 보기", source: "이데일리", meta: "6시간 전" },
  //       { id: "n-005935-2", title: "우선주 수급 둔화… 거래 관심 제한적", source: "서울경제", meta: "1일 전" },
  //     ],
  //   },
  // })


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
  }
})
