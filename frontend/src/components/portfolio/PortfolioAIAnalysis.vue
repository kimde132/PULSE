<template>
  <div class="rounded-xl border border-gray-200 bg-white shadow-lg">
    <div class="border-b border-gray-100 bg-gradient-to-r from-blue-50 to-white px-6 py-5">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-gradient-to-br from-purple-600 to-blue-600">
            <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
          </div>
          <div>
            <h2 class="text-lg font-bold text-gray-900">AI 포트폴리오 분석</h2>
            <p class="text-xs text-gray-500">LLM 기반 종합 분석</p>
          </div>
        </div>
        <button
          @click="analyzePortfolio"
          :disabled="isAnalyzing"
          class="flex items-center gap-2 rounded-lg bg-gradient-to-r from-purple-600 to-blue-600 px-4 py-2 text-sm font-bold text-white shadow-md transition-all hover:from-purple-700 hover:to-blue-700 hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <svg v-if="!isAnalyzing" class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
          <div v-else class="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
          {{ isAnalyzing ? '분석 중...' : '분석 시작' }}
        </button>
      </div>
    </div>

    <div class="p-6">
      <div v-if="!analysis && !isAnalyzing" class="text-center py-12">
        <svg class="mx-auto h-16 w-16 text-gray-300 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
        </svg>
        <p class="text-sm font-medium text-gray-500 mb-2">AI 분석을 시작하세요</p>
        <p class="text-xs text-gray-400">포트폴리오를 종합적으로 분석하여 인사이트를 제공합니다</p>
      </div>

      <div v-if="isAnalyzing" class="flex items-center justify-center py-12">
        <div class="text-center">
          <div class="inline-block h-12 w-12 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent mb-4"></div>
          <p class="text-sm font-medium text-gray-600">AI가 포트폴리오를 분석하고 있습니다...</p>
        </div>
      </div>

      <div v-if="analysis && !isAnalyzing" class="bg-white rounded-xl border border-gray-200 p-6 shadow-sm">
        <div class="prose prose-sm max-w-none">
          <div class="text-sm text-gray-700 leading-relaxed space-y-3 whitespace-pre-line" v-html="formatAnalysisText(analysis)"></div>
        </div>
      </div>

      <div v-if="error" class="mt-4 rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
        {{ error }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  portfolioData: {
    type: Object,
    required: true
  }
})

const analysis = ref('')
const isAnalyzing = ref(false)
const error = ref(null)

const formatAnalysisText = (text) => {
  if (!text) return ''
  
  let formatted = text
    // 강조 표시 (**텍스트**)
    .replace(/\*\*(.+?)\*\*/g, '<strong class="font-semibold text-gray-900">$1</strong>')
    // 기울임 (*텍스트*)
    .replace(/\*(.+?)\*/g, '<em class="italic text-gray-800">$1</em>')
    // 숫자로 시작하는 리스트 (1. 2. 등)
    .replace(/^(\d+)\.\s+(.+)$/gm, '<div class="mt-2 mb-1"><span class="text-purple-600 font-semibold">$1.</span> <span>$2</span></div>')
    // 일반 리스트 (- 또는 •)
    .replace(/^[-•]\s+(.+)$/gm, '<div class="mt-1 mb-1 pl-4"><span class="text-gray-400">•</span> <span>$1</span></div>')
  
  return formatted
}

const analyzePortfolio = async () => {
  isAnalyzing.value = true
  error.value = null
  analysis.value = ''

  try {
    const response = await fetch('http://127.0.0.1:8000/api/portfolio/analyze/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(props.portfolioData)
    })

    if (!response.ok) {
      throw new Error('분석 중 오류가 발생했습니다.')
    }

    const data = await response.json()
    if (data.success) {
      analysis.value = data.analysis
    } else {
      throw new Error(data.error || '분석 실패')
    }
  } catch (e) {
    error.value = e.message || '오류가 발생했습니다.'
    console.error('Error analyzing portfolio:', e)
  } finally {
    isAnalyzing.value = false
  }
}
</script>

