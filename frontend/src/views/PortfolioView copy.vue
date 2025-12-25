<template>
  <div class="min-h-[calc(100vh-56px)] bg-gradient-to-b from-slate-50 to-white">
    <div class="mx-auto max-w-6xl px-6 py-10">
      <div class="mb-6 flex items-center gap-4">
        <h1 class="text-3xl font-extrabold text-slate-900">내 자산 <span class="text-slate-400">'디테일</span></h1>
      </div>

      <div class="grid grid-cols-12 gap-6">
        <!-- Left -->
        <div class="col-span-12 lg:col-span-4">
          <PortfolioProfileCard
            :user="p.user"
            :totalAssetText="p.totalAssetText"
          >
            <div class="mt-8">
              <PortfolioDonutChart :allocation="p.allocation" />
            </div>
          </PortfolioProfileCard>
        </div>

        <!-- Right -->
        <div class="col-span-12 lg:col-span-8 space-y-6">
          <PortfolioRecommendationCard :rec="p.recommendation" />
          <PortfolioHoldingsGuideCard :guide="p.guide" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue"
import { usePortfolioStore } from "@/stores/portfolio"

import PortfolioProfileCard from "@/components/portfolio/PortfolioProfileCard.vue"
import PortfolioDonutChart from "@/components/portfolio/PortfolioDonutChart.vue"
import PortfolioRecommendationCard from "@/components/portfolio/PortfolioRecommendationCard.vue"
import PortfolioHoldingsGuideCard from "@/components/portfolio/PortfolioHoldingsGuideCard.vue"

const store = usePortfolioStore()

const p = computed(() => ({
  user: store.user,
  totalAssetText: store.totalAssetText,
  allocation: store.allocation,
  recommendation: store.recommendation,
  guide: store.guide,
}))
</script>
