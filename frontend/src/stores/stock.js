import { defineStore } from "pinia"
import { computed, ref } from "vue"

export const useStockStore = defineStore("stock", () => {
  // ---------- state (mock) ----------
  const marketRows = ref([
    {
      name: "삼성전자",
      code: "005930",
      price: 13300,
      changePct: -1.47,
      comments: 990,      // 🔥 hot 기준(댓글 수)
      sentiment: 99,
      summary: "삼성전자 관련 댓글이 급증하며 투자 심리가 빠르게 반응 중입니다.",
    },
    {
      name: "카카오",
      code: "035720",
      price: 28500,
      changePct: -2.03,
      comments: 1960,
      sentiment: 82,
      summary: "카카오 이슈/뉴스 언급이 늘면서 단기 변동성 확대 구간으로 보입니다.",
    },
    {
      name: "네이버",
      code: "035420",
      price: 14500,
      changePct: -1.83,
      comments: 864,
      sentiment: 80,
      summary: "네이버는 일정한 언급량 유지, 종목별 키워드가 분산되는 양상입니다.",
    },
    {
      name: "삼성전자(우)",
      code: "005935",
      price: 17000,
      changePct: -0.55,
      comments: 111,
      sentiment: 85,
      summary: "우선주는 변동 폭이 상대적으로 작고 거래 관심은 제한적입니다.",
    },
    {
      name: "현대차",
      code: "005380",
      price: 8500,
      changePct: -1.33,
      comments: 137,
      sentiment: 70,
      summary: "관련 키워드(실적/환율/글로벌 수요)가 혼재되어 중립~보수적 흐름입니다.",
    },
    {
      name: "LG에너지솔루션",
      code: "373220",
      price: 9000,
      changePct: -0.03,
      comments: 219,
      sentiment: 67,
      summary: "중립적인 언급이 많고 이벤트성 키워드가 일부 관찰됩니다.",
    },
    {
      name: "SK하이닉스",
      code: "000660",
      price: 4800,
      changePct: -0.37,
      comments: 750,
      sentiment: 53,
      summary: "단기 이슈보다 시장 전반 분위기에 동조하는 양상이 강합니다.",
    },
  ])

  const summary = ref({
    changePct: 17.09,
    up: 128,
    down: 74,
    flat: 22,
  })

  const isLoading = ref(false)
  const error = ref(null)

  // ✅ 종목별 미디어 목업 데이터(나중에 API로 교체)
  const mediaByCode = ref({
    "005930": {
      youtube: [
        { id: "yt-005930-1", title: "삼성전자 2% 급변? 투자자들이 주목하는 이유", channel: "머니채널", meta: "12분 · 1.2만 조회" },
        { id: "yt-005930-2", title: "삼성전자 단기/중기 시나리오 정리", channel: "주식연구소", meta: "19분 · 8천 조회" },
        { id: "yt-005930-3", title: "실적/수급 키워드로 보는 삼성전자", channel: "마켓브리핑", meta: "14분 · 9천 조회" },
      ],
      news: [
        { id: "n-005930-1", title: "삼성전자, 미국 수요 회복 기대감에 투자심리 개선", source: "연합뉴스", meta: "3시간 전" },
        { id: "n-005930-2", title: "삼성전자, 반도체 업황 반등 시그널… 관전 포인트는", source: "한국경제", meta: "5시간 전" },
        { id: "n-005930-3", title: "외국인 순매수 전환… 삼성전자 수급 변화 주목", source: "매일경제", meta: "1일 전" },
      ],
    },

    "005935": {
      youtube: [
        { id: "yt-005935-1", title: "삼성전자우, 우선주 프리미엄과 투자 포인트", channel: "주식연구소", meta: "11분 · 3천 조회" },
        { id: "yt-005935-2", title: "우선주 전략: 변동성 낮춘 포트폴리오 구성", channel: "머니채널", meta: "16분 · 2.1천 조회" },
      ],
      news: [
        { id: "n-005935-1", title: "우선주 투자, 배당/변동성 관점에서 다시 보기", source: "이데일리", meta: "6시간 전" },
        { id: "n-005935-2", title: "우선주 수급 둔화… 거래 관심 제한적", source: "서울경제", meta: "1일 전" },
      ],
    },
  })


  // ---------- computed (getters style) ----------
  // 댓글 많은 순으로 hot items 구성 (기본 3개)
  const hotItems = computed(() => {
    return [...marketRows.value]
      .sort((a, b) => b.comments - a.comments)
      .slice(0, 3)
      .map((row) => ({
        name: row.name,
        code: row.code,
        score: Math.min(9.9, Math.max(0, row.sentiment / 10)), // 임시 점수(0~9.9)
        summary: row.summary,
        comments: row.comments,
      }))
  })

  const findByCode = (code) => marketRows.value.find((r) => r.code === code) || null
  const getMedia = (code) => {
    return mediaByCode.value[code] ?? { youtube: [], news: [] }
  }


  // ---------- actions (나중에 axios 연결 자리) ----------
  const fetchMarketOverview = async () => {
    isLoading.value = true
    error.value = null
    try {
      // TODO: axios 연결하면 여기서 데이터를 받아서 marketRows/summary를 갱신
      // const { data } = await axios.get(...)
      // marketRows.value = normalize(data.rows)
      // summary.value = data.summary
    } catch (e) {
      error.value = e
    } finally {
      isLoading.value = false
    }
  }

  // ---------- helpers (optional) ----------
  const formatKRW = (n) => `${Number(n).toLocaleString("ko-KR")}원`
  const formatCount = (n) => `${Number(n).toLocaleString("ko-KR")}수`



  return {
    // state
    marketRows,
    summary,
    isLoading,
    error,

    // computed
    hotItems,
    findByCode,
    mediaByCode,
    getMedia,

    // actions
    fetchMarketOverview,

    // helpers
    formatKRW,
    formatCount,
  }
})
