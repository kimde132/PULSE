import { defineStore } from "pinia"
import { computed, ref } from "vue"

export const useUserStore = defineStore("user", () => {
  const me = ref({
    id: "u-001",
    name: "김이정",
    subtitle: "사용자 뷰타에 1 건계 열람",
    avatarLetter: "P",

    // 마이페이지용(가상)
    email: "pulse@example.com",
    birthDate: "1999-01-01",
  })

  // 포트폴리오 원천 데이터
  const holdings = ref([
    { code: "000270", name: "기아", sector: "자동차", qty: 3, avgPrice: 82000, currentPrice: 88000 },
    { code: "005930", name: "삼성전자", sector: "반도체", qty: 5, avgPrice: 72000, currentPrice: 74500 },
    { code: "035420", name: "NAVER", sector: "IT", qty: 1, avgPrice: 210000, currentPrice: 205000 },
  ])

  const totalAssetKRW = computed(() =>
    holdings.value.reduce((sum, h) => sum + h.qty * h.currentPrice, 0)
  )

  function updateProfile(patch) {
    me.value = { ...me.value, ...patch }
  }

  return { me, holdings, totalAssetKRW, updateProfile }
})
