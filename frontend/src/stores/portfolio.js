import { defineStore, storeToRefs } from "pinia"
import { computed, ref } from "vue"
import { useUserStore } from "@/stores/user"

export const usePortfolioStore = defineStore("portfolio", () => {
  const userStore = useUserStore()
  const { me, holdings, totalAssetKRW } = storeToRefs(userStore)

  // ✅ 기존 인터페이스 유지: user
  const user = computed(() => ({
    name: me.value.name,
    subtitle: me.value.subtitle,
    avatarLetter: me.value.avatarLetter,
  }))

  // ✅ 기존 인터페이스 유지: totalAssetKRW
  // (여기서는 userStore의 computed를 그대로 노출)
  // 주의: storeToRefs로 받아왔으니 totalAssetKRW는 ref-like (computedRef)
  // 그대로 return 하면 컴포넌트에서는 store.totalAssetKRW.value가 필요할 수 있음
  // => 기존처럼 number로 쓰고 싶으면 computed로 "number" 형태로 한 번 더 감싸자.
  const totalAssetKRWNumber = computed(() => totalAssetKRW.value)

  // ✅ 도넛 차트 비중: holdings 기반 자동 생성 (라벨/퍼센트)
  const allocation = computed(() => {
    const bySector = new Map()
    for (const h of holdings.value) {
      const v = h.qty * h.currentPrice
      bySector.set(h.sector, (bySector.get(h.sector) ?? 0) + v)
    }

    const total = totalAssetKRW.value || 1
    return [...bySector.entries()]
      .map(([label, v]) => ({ label, value: Math.round((v / total) * 100) }))
      .sort((a, b) => b.value - a.value)
  })

  // ✅ recommendation: (임시 mock) user/holdings 기반으로 “그럴듯하게”
  // 추후 AI/백엔드로 교체하기 쉬운 자리
  const recommendation = computed(() => {
    const topSector = allocation.value[0]?.label ?? "자동차"
    const topHolding =
      holdings.value.find((h) => h.sector === topSector) ?? holdings.value[0]

    return {
      header: `🚗 ${topSector} 섹터에 관심이 많으시네요?\n지금 가장 핫한 종목은 ${topHolding?.name ?? "기아"}입니다.`,
      stockName: topHolding?.name ?? "기아",
      stockCode: topHolding?.code ?? "000270",
      badgeScore: 88,
      reasonTitle: "이유",
      reasonText: "최근 수주 관련 긍정 여론 급증",
      cta: "적용 보기",
    }
  })

  // ✅ guide: 일단은 기존 mock 유지(나중에 holdings 기반 생성 가능)
  const guide = ref({
    title: "보유 종목 행동 가이드",
    subtitle: "보유 종목 행동 가이드를 켜 해보세요.",
    items: [
      { title: "관찰 유지", desc: "감정 점수 변동폭이 작아 추세 확인 권장" },
      { title: "주의 필요", desc: "댓글 급증 + 변동성 증가 → 뉴스 탭 확인" },
      { title: "추가 조사", desc: "섹터 내 대체 종목 비교 후 판단" },
    ],
  })

  const totalAssetText = computed(() => {
    return `${new Intl.NumberFormat("ko-KR").format(totalAssetKRW.value)}원`
  })

  return {
    // ✅ 기존과 동일한 API 제공
    user,
    totalAssetKRW: totalAssetKRWNumber, // 기존 코드 호환성 위해 number로 제공
    allocation,
    recommendation,
    guide,
    totalAssetText,

    // (추가) 포트폴리오 테이블 만들 때 바로 쓰라고 노출해둠
    holdings,
  }
})
