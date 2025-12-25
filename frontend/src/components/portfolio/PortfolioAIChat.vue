<template>
  <div class="rounded-xl border border-gray-200 bg-white shadow-lg">
    <div class="border-b border-gray-100 bg-gradient-to-r from-blue-50 to-white px-6 py-5">
      <div class="flex items-center gap-3">
        <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-gradient-to-br from-purple-600 to-blue-600">
          <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
          </svg>
        </div>
        <div>
          <h2 class="text-lg font-bold text-gray-900">AI 포트폴리오 상담</h2>
          <p class="text-xs text-gray-500">포트폴리오에 대해 질문하세요</p>
        </div>
      </div>
    </div>

    <div class="flex h-[500px] flex-col">
      <!-- Chat Messages -->
      <div class="flex-1 overflow-y-auto p-6 space-y-4">
        <div v-if="messages.length === 0" class="flex items-center justify-center h-full">
          <div class="text-center">
            <svg class="mx-auto h-16 w-16 text-gray-300 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
            </svg>
            <p class="text-sm font-medium text-gray-500 mb-2">포트폴리오에 대해 질문해보세요</p>
            <p class="text-xs text-gray-400">예: "내 포트폴리오 비중이 어때?", "어떤 종목이 좋을까?"</p>
          </div>
        </div>

        <div v-for="(message, index) in messages" :key="index" class="flex" :class="message.role === 'user' ? 'justify-end' : 'justify-start'">
          <div
            class="max-w-[80%] rounded-lg px-4 py-3"
            :class="message.role === 'user' 
              ? 'bg-blue-600 text-white' 
              : 'bg-gray-100 text-gray-800'"
          >
            <div class="text-sm font-medium whitespace-pre-wrap">{{ message.content }}</div>
            <div class="text-xs mt-1 opacity-70">
              {{ formatTime(message.timestamp) }}
            </div>
          </div>
        </div>

        <div v-if="isLoading" class="flex justify-start">
          <div class="max-w-[80%] rounded-lg bg-gray-100 px-4 py-3">
            <div class="flex items-center gap-2">
              <div class="h-2 w-2 animate-bounce rounded-full bg-gray-400"></div>
              <div class="h-2 w-2 animate-bounce rounded-full bg-gray-400" style="animation-delay: 0.2s"></div>
              <div class="h-2 w-2 animate-bounce rounded-full bg-gray-400" style="animation-delay: 0.4s"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- Input Area -->
      <div class="border-t border-gray-100 p-4">
        <form @submit.prevent="sendMessage" class="flex gap-2">
          <input
            v-model="inputMessage"
            type="text"
            placeholder="포트폴리오에 대해 질문하세요..."
            class="flex-1 rounded-lg border border-gray-300 px-4 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
            :disabled="isLoading"
          />
          <button
            type="submit"
            :disabled="!inputMessage.trim() || isLoading"
            class="rounded-lg bg-gradient-to-r from-purple-600 to-blue-600 px-6 py-2 text-sm font-bold text-white shadow-md transition-all hover:from-purple-700 hover:to-blue-700 hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <svg v-if="!isLoading" class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
            </svg>
            <div v-else class="h-5 w-5 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
          </button>
        </form>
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

const messages = ref([])
const inputMessage = ref('')
const isLoading = ref(false)

const sendMessage = async () => {
  if (!inputMessage.value.trim() || isLoading.value) return

  const userMessage = inputMessage.value.trim()
  inputMessage.value = ''

  // 사용자 메시지 추가
  messages.value.push({
    role: 'user',
    content: userMessage,
    timestamp: new Date()
  })

  isLoading.value = true

  try {
    const response = await fetch('http://127.0.0.1:8000/api/portfolio/ask/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        question: userMessage,
        portfolio_data: props.portfolioData
      })
    })

    if (!response.ok) {
      throw new Error('답변을 받는 중 오류가 발생했습니다.')
    }

    const data = await response.json()
    if (data.success) {
      messages.value.push({
        role: 'assistant',
        content: data.answer,
        timestamp: new Date()
      })
    } else {
      throw new Error(data.error || '답변 실패')
    }
  } catch (e) {
    messages.value.push({
      role: 'assistant',
      content: `오류가 발생했습니다: ${e.message}`,
      timestamp: new Date()
    })
    console.error('Error sending message:', e)
  } finally {
    isLoading.value = false
  }
}

const formatTime = (date) => {
  return new Date(date).toLocaleTimeString('ko-KR', {
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>

