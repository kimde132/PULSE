<template>
  <div class="rounded-2xl border bg-white shadow-sm overflow-hidden">
    <div class="flex items-center gap-8 border-b border-slate-200 px-8 bg-white">
      <button
        v-for="t in tabs"
        :key="t.key"
        type="button"
        class="py-4 text-base font-bold transition-colors relative"
        :class="active === t.key ? 'text-blue-600' : 'text-slate-400 hover:text-slate-600'"
        @click="active = t.key"
      >
        {{ t.label }}
        <span 
          v-if="active === t.key" 
          class="absolute bottom-0 left-0 h-[3px] w-full bg-blue-600 rounded-t-full"
        ></span>
      </button>
    </div>

    <div class="p-8 bg-slate-50/50 min-h-[500px]">
      
      <div v-if="active === 'analysis'" class="space-y-6">
        <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 class="text-lg font-bold text-slate-800 mb-3">📋 핵심 요약</h3>
          <p class="text-slate-600 leading-relaxed whitespace-pre-line">
            {{ stock.summary || '종목 요약 정보가 업데이트 중입니다.' }}
          </p>
        </div>
        <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 class="text-lg font-bold text-slate-800 mb-3">🔍 주요 포인트</h3>
          <ul class="list-disc list-inside space-y-2 text-slate-600 text-sm">
            <li>최근 거래량 추이와 감정 점수의 변화를 비교해보세요.</li>
            <li>관련 뉴스와 커뮤니티 여론의 긍/부정 비율을 확인하세요.</li>
            <li>외국인/기관 수급 현황과 대조해보는 것을 권장합니다.</li>
          </ul>
        </div>
      </div>

      <div v-else-if="active === 'media'">
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 h-full">
          
          <div class="flex flex-col h-full">
            <h3 class="text-lg font-bold text-slate-900 flex items-center gap-2 mb-4">
              <span class="text-red-600 text-xl">▶</span> YouTube
            </h3>
            
            <div class="flex-1 overflow-y-auto pr-2 custom-scrollbar max-h-[600px] space-y-3">
              <template v-if="stockStore.youtubeVideos?.length > 0">
                <div 
                  v-for="video in stockStore.youtubeVideos" 
                  :key="video.videoId" 
                  class="group flex gap-4 p-3 bg-white rounded-xl border border-slate-200 hover:border-red-200 hover:ring-2 hover:ring-red-50 cursor-pointer transition-all shadow-sm"
                  @click="openYoutube(video.videoId)"
                >
                  <div class="w-36 h-24 flex-shrink-0 bg-slate-100 rounded-lg overflow-hidden relative">
                    <img :src="video.thumbnail" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" alt="thumb">
                  </div>
                  <div class="flex-1 min-w-0 flex flex-col justify-center">
                    <h4 class="text-sm font-bold text-slate-800 line-clamp-2 leading-snug group-hover:text-red-600 transition-colors">
                      {{ video.title }}
                    </h4>
                    <p class="text-xs text-slate-400 mt-2">{{ video.publishedAt }}</p>
                  </div>
                </div>
              </template>
              
              <div v-else class="py-12 text-center text-slate-400 bg-white rounded-xl border border-dashed border-slate-200">
                관련 유튜브 영상이 없습니다.
              </div>
            </div>
          </div>

          <div class="flex flex-col h-full">
            <h3 class="text-lg font-bold text-slate-900 flex items-center gap-2 mb-4">
              <span class="text-green-500 text-xl font-black">N</span> News
            </h3>

            <div class="flex-1 overflow-y-auto pr-2 custom-scrollbar max-h-[600px] space-y-3">
              <template v-if="stockStore.newsList?.length > 0">
                <div 
                  v-for="(news, idx) in stockStore.newsList" 
                  :key="idx" 
                  class="group p-4 bg-white rounded-xl border border-slate-200 hover:border-green-300 hover:ring-2 hover:ring-green-50 cursor-pointer transition-all shadow-sm"
                  @click="openLink(news.link)"
                >
                  <h4 class="text-sm font-bold text-slate-900 mb-1 leading-snug group-hover:text-green-600 transition-colors" v-html="cleanText(news.title)"></h4>
                  <p class="text-xs text-slate-500 line-clamp-2" v-html="cleanText(news.description)"></p>
                  <div class="mt-2 text-[10px] text-slate-400 font-medium text-right border-t border-slate-50 pt-2">
                    {{ formatDate(news.pubDate || news.pub_date) }}
                  </div>
                </div>
              </template>
              
              <div v-else class="py-12 text-center text-slate-400 bg-white rounded-xl border border-dashed border-slate-200">
                관련 뉴스가 없습니다.
              </div>
            </div>
          </div>

        </div>
      </div>

      <div v-else class="flex flex-col items-center justify-center py-20 text-center bg-white rounded-xl border border-slate-200 border-dashed">
        <div class="h-16 w-16 bg-blue-50 rounded-full flex items-center justify-center text-3xl mb-4 text-blue-500">💬</div>
        <h3 class="text-lg font-bold text-slate-700">커뮤니티</h3>
        <p class="text-slate-500 mt-1">곧 종목 토론방 기능이 오픈됩니다.</p>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref } from "vue"
import { useStockStore } from "@/stores/stock"

defineProps({
  stock: { type: Object, default: null },
})

const stockStore = useStockStore()
const active = ref("analysis")

const tabs = [
  { key: "analysis", label: "분석" },
  { key: "media", label: "미디어" },
  { key: "community", label: "커뮤니티" },
]

// --- Helpers ---
const openYoutube = (videoId) => window.open(`https://www.youtube.com/watch?v=${videoId}`, '_blank')
const openLink = (url) => { if(url) window.open(url, '_blank') }

const cleanText = (text) => {
  if (!text) return ''
  return text
    .replace(/&quot;/g, '"')
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/<b>/g, '<span class="text-green-600 bg-green-50 px-0.5 rounded font-bold">')
    .replace(/<\/b>/g, '</span>')
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleString('ko-KR', {
    month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit'
  })
}
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 5px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 10px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}
</style>