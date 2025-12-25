<template>
  <div class="rounded-xl border border-gray-200 bg-white shadow-sm overflow-hidden">
    <div class="flex items-center gap-8 border-b border-gray-200 px-8 bg-white">
      <button
        v-for="t in tabs"
        :key="t.key"
        type="button"
        class="py-4 text-base font-bold transition-colors relative"
        :class="active === t.key ? 'text-blue-600' : 'text-gray-400 hover:text-gray-600'"
        @click="active = t.key"
      >
        {{ t.label }}
        <span 
          v-if="active === t.key" 
          class="absolute bottom-0 left-0 h-[3px] w-full bg-blue-600 rounded-t-full"
        ></span>
      </button>
    </div>

    <div class="p-8 bg-gray-50/50 min-h-[500px]">
      
      <div v-if="active === 'analysis'" class="space-y-6">
        <!-- 분석 버튼 -->
        <div class="flex items-center justify-between bg-white rounded-xl border border-gray-200 p-4 shadow-sm">
          <div>
            <h3 class="text-lg font-bold text-gray-900">🤖 AI 종목 분석</h3>
            <p class="text-sm text-gray-500 mt-1">가격, 감정 점수, 뉴스, 커뮤니티를 종합 분석합니다</p>
          </div>
          <button
            @click="analyzeStock"
            :disabled="stockStore.isAnalyzing"
            class="inline-flex items-center gap-2 rounded-lg bg-gradient-to-r from-blue-600 to-purple-600 px-5 py-2.5 text-sm font-bold text-white shadow-md transition-all hover:from-blue-700 hover:to-purple-700 hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <svg v-if="!stockStore.isAnalyzing" class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            <div v-else class="h-5 w-5 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
            {{ stockStore.isAnalyzing ? '분석 중...' : '분석 시작' }}
          </button>
        </div>

        <!-- 분석 결과 -->
        <div v-if="stockStore.stockAnalysis" class="bg-white rounded-xl border border-gray-200 p-6 shadow-sm">
          <div class="mb-4 pb-4 border-b border-gray-100">
            <h3 class="text-lg font-bold text-gray-900">분석 결과</h3>
          </div>
          <div class="prose prose-sm max-w-none">
            <div class="text-sm text-gray-700 leading-relaxed space-y-3 whitespace-pre-line" v-html="formatAnalysisText(stockStore.stockAnalysis)"></div>
          </div>
        </div>

        <!-- 분석 전 기본 정보 -->
        <div v-else class="space-y-4">
          <div class="bg-white rounded-xl border border-gray-200 p-6 shadow-sm">
            <h3 class="text-lg font-bold text-gray-900 mb-3">📋 종목 정보</h3>
            <div class="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span class="text-gray-500">현재가</span>
                <p class="text-lg font-bold text-gray-900 mt-1">{{ stockStore.formatKRW(props.stock?.price || 0) }}</p>
              </div>
              <div>
                <span class="text-gray-500">등락률</span>
                <p class="text-lg font-bold mt-1" :class="(props.stock?.changePct || 0) >= 0 ? 'text-red-600' : 'text-blue-600'">
                  {{ (props.stock?.changePct || 0) >= 0 ? '+' : '' }}{{ ((props.stock?.changePct || 0)).toFixed(2) }}%
                </p>
              </div>
              <div>
                <span class="text-gray-500">거래량</span>
                <p class="text-lg font-bold text-gray-900 mt-1">{{ stockStore.formatVolume(props.stock?.volume || 0) }}</p>
              </div>
              <div>
                <span class="text-gray-500">감정 점수</span>
                <p class="text-lg font-bold mt-1" :class="getSentimentColor(props.stock?.sentiment_score || 50)">
                  {{ props.stock?.sentiment_score || 50 }}/100
                </p>
              </div>
            </div>
          </div>

          <div class="bg-gradient-to-br from-blue-50 to-purple-50 rounded-xl border border-blue-200 p-6 shadow-sm">
            <div class="flex items-start gap-3">
              <div class="flex-shrink-0">
                <div class="h-10 w-10 rounded-full bg-blue-600 flex items-center justify-center text-white text-xl">
                  💡
                </div>
              </div>
              <div>
                <h4 class="font-bold text-gray-900 mb-2">AI 분석 시작하기</h4>
                <p class="text-sm text-gray-700 leading-relaxed">
                  위의 "분석 시작" 버튼을 클릭하면 현재 종목의 가격, 감정 점수, 최신 뉴스, 커뮤니티 반응을 종합적으로 분석하여 
                  투자 인사이트를 제공합니다.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-else-if="active === 'media'">
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 h-full">
          
          <div class="flex flex-col h-full">
            <h3 class="text-lg font-bold text-gray-900 flex items-center gap-2 mb-4">
              <span class="text-red-600 text-xl">▶</span> YouTube
            </h3>
            
            <div class="flex-1 overflow-y-auto pr-2 custom-scrollbar max-h-[600px] space-y-3">
              <template v-if="stockStore.youtubeVideos?.length > 0">
                <div 
                  v-for="video in stockStore.youtubeVideos" 
                  :key="video.videoId" 
                  class="group flex gap-4 p-3 bg-white rounded-xl border border-gray-200 hover:border-red-200 hover:ring-2 hover:ring-red-50 cursor-pointer transition-all shadow-sm"
                  @click="openYoutube(video.videoId)"
                >
                  <div class="w-36 h-24 flex-shrink-0 bg-gray-100 rounded-lg overflow-hidden relative">
                    <img :src="video.thumbnail" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" alt="thumb">
                  </div>
                  <div class="flex-1 min-w-0 flex flex-col justify-center">
                    <h4 class="text-sm font-bold text-gray-900 line-clamp-2 leading-snug group-hover:text-red-600 transition-colors">
                      {{ video.title }}
                    </h4>
                    <p class="text-xs text-gray-500 mt-2">{{ video.publishedAt }}</p>
                  </div>
                </div>
              </template>
              
              <div v-else class="py-12 text-center text-gray-400 bg-white rounded-xl border border-dashed border-gray-200">
                관련 유튜브 영상이 없습니다.
              </div>
            </div>
          </div>

          <div class="flex flex-col h-full">
            <h3 class="text-lg font-bold text-gray-900 flex items-center gap-2 mb-4">
              <span class="text-green-500 text-xl font-black">N</span> News
            </h3>

            <div class="flex-1 overflow-y-auto pr-2 custom-scrollbar max-h-[600px] space-y-3">
              <template v-if="stockStore.newsList?.length > 0">
                <div 
                  v-for="(news, idx) in stockStore.newsList" 
                  :key="idx" 
                  class="group p-4 bg-white rounded-xl border border-gray-200 hover:border-green-300 hover:ring-2 hover:ring-green-50 cursor-pointer transition-all shadow-sm"
                  @click="openLink(news.link)"
                >
                  <h4 class="text-sm font-bold text-gray-900 mb-1 leading-snug group-hover:text-green-600 transition-colors" v-html="cleanText(news.title)"></h4>
                  <p class="text-xs text-gray-600 line-clamp-2" v-html="cleanText(news.description)"></p>
                  <div class="mt-2 text-[10px] text-gray-500 font-medium text-right border-t border-gray-50 pt-2">
                    {{ formatDate(news.pubDate || news.pub_date) }}
                  </div>
                </div>
              </template>
              
              <div v-else class="py-12 text-center text-gray-400 bg-white rounded-xl border border-dashed border-gray-200">
                관련 뉴스가 없습니다.
              </div>
            </div>
          </div>

        </div>
      </div>

      <div v-else class="flex flex-col h-full">
        <h3 class="text-lg font-bold text-gray-900 flex items-center gap-2 mb-4">
          <span class="text-purple-600 text-xl">💬</span> 토스 커뮤니티
        </h3>

        <div class="flex-1 overflow-y-auto pr-2 custom-scrollbar max-h-[600px] space-y-3">
          <template v-if="stockStore.communityComments?.length > 0">
            <div 
              v-for="comment in stockStore.communityComments" 
              :key="comment.comment_id" 
              class="group p-4 bg-white rounded-xl border border-gray-200 hover:border-purple-300 hover:ring-2 hover:ring-purple-50 transition-all shadow-sm"
            >
              <p class="text-sm text-gray-800 leading-relaxed whitespace-pre-wrap">
                {{ comment.comment }}
              </p>
              <div class="mt-3 flex items-center justify-between text-xs text-gray-500 border-t border-gray-50 pt-2">
                <span v-if="comment.written_at">
                  {{ formatRelativeTime(comment.written_at) }}
                </span>
                <span v-else-if="comment.created_at">
                  {{ formatRelativeTime(comment.created_at) }}
                </span>
                <span class="text-purple-600 font-semibold">토스 커뮤니티</span>
              </div>
            </div>
          </template>
          
          <div v-else class="py-12 text-center text-gray-400 bg-white rounded-xl border border-dashed border-gray-200">
            <div class="h-12 w-12 bg-purple-50 rounded-full flex items-center justify-center text-2xl mb-3 mx-auto text-purple-500">💬</div>
            <p class="text-sm">아직 커뮤니티 댓글이 없습니다.</p>
            <p class="text-xs mt-1 text-gray-400">데이터 수집이 진행되면 댓글이 표시됩니다.</p>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref } from "vue"
import { useStockStore } from "@/stores/stock"

const props = defineProps({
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

const formatRelativeTime = (dateString) => {
  if (!dateString) return ''
  const now = new Date()
  const date = new Date(dateString)
  const diffMs = now - date
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)

  if (diffMins < 1) return '방금 전'
  if (diffMins < 60) return `${diffMins}분 전`
  if (diffHours < 24) return `${diffHours}시간 전`
  if (diffDays < 7) return `${diffDays}일 전`
  
  return date.toLocaleString('ko-KR', {
    month: 'long', 
    day: 'numeric', 
    hour: '2-digit', 
    minute: '2-digit'
  })
}

const getSentimentColor = (score) => {
  if (score >= 70) return 'text-red-600'
  if (score <= 30) return 'text-blue-600'
  return 'text-gray-600'
}

const analyzeStock = async () => {
  if (!props.stock) return
  
  // 종목 데이터 준비
  const stockData = {
    stock_name: props.stock.name,
    price: props.stock.price || 0,
    change_pct: props.stock.changePct || 0,
    sentiment_score: props.stock.sentiment_score || 50,
    volume: props.stock.volume || 0,
    news_titles: stockStore.newsList?.slice(0, 5).map(n => n.title) || [],
    comments: stockStore.communityComments?.slice(0, 5).map(c => ({ comment: c.comment })) || [],
  }
  
  await stockStore.fetchStockAnalysis(stockData)
}

const formatAnalysisText = (text) => {
  if (!text) return ''
  
  let formatted = text
    // 강조 표시 (**텍스트**)
    .replace(/\*\*(.+?)\*\*/g, '<strong class="font-semibold text-gray-900">$1</strong>')
    // 기울임 (*텍스트*)
    .replace(/\*(.+?)\*/g, '<em class="italic text-gray-800">$1</em>')
    // 숫자로 시작하는 리스트 (1. 2. 등)
    .replace(/^(\d+)\.\s+(.+)$/gm, '<div class="mt-2 mb-1"><span class="text-blue-600 font-semibold">$1.</span> <span>$2</span></div>')
    // 일반 리스트 (- 또는 •)
    .replace(/^[-•]\s+(.+)$/gm, '<div class="mt-1 mb-1 pl-4"><span class="text-gray-400">•</span> <span>$1</span></div>')
  
  return formatted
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
  background: #d1d5db;
  border-radius: 10px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: #9ca3af;
}
</style>