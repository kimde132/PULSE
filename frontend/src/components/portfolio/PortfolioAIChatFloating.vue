<template>
  <!-- 플로팅 버튼 -->
  <button
    v-if="!isOpen"
    @click="isOpen = true"
    class="fixed bottom-6 right-6 z-50 flex h-16 w-16 items-center justify-center rounded-full bg-gradient-to-br from-purple-600 to-blue-600 text-white shadow-2xl transition-all hover:scale-110 hover:shadow-3xl"
  >
    <svg class="h-8 w-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
    </svg>
    <span v-if="unreadCount > 0" class="absolute -top-1 -right-1 flex h-6 w-6 items-center justify-center rounded-full bg-red-500 text-xs font-bold text-white">
      {{ unreadCount > 9 ? '9+' : unreadCount }}
    </span>
  </button>

  <!-- 채팅 모달 -->
  <div
    v-if="isOpen"
    class="fixed bottom-6 right-6 z-50 flex h-[600px] w-[400px] flex-col rounded-xl border border-gray-200 bg-white shadow-2xl"
  >
    <!-- 헤더 -->
    <div class="flex items-center justify-between border-b border-gray-100 bg-gradient-to-r from-purple-600 to-blue-600 px-6 py-4">
      <div class="flex items-center gap-3">
        <div class="flex h-10 w-10 items-center justify-center rounded-full bg-white/20 backdrop-blur-sm">
          <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
          </svg>
        </div>
        <div>
          <h3 class="text-lg font-bold text-white">AI 포트폴리오 상담</h3>
          <p class="text-xs text-purple-100">포트폴리오에 대해 질문하세요</p>
        </div>
      </div>
      <button
        @click="isOpen = false"
        class="rounded-lg p-1.5 text-white transition-colors hover:bg-white/20"
      >
        <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>

    <!-- 채팅 메시지 영역 -->
    <div class="flex-1 overflow-y-auto bg-gray-50 p-4 space-y-4">
      <div v-if="messages.length === 0" class="flex items-center justify-center h-full">
        <div class="text-center">
          <svg class="mx-auto h-16 w-16 text-gray-300 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
          </svg>
          <p class="text-sm font-medium text-gray-500 mb-2">포트폴리오에 대해 질문해보세요</p>
          <div class="space-y-2">
            <button
              v-for="suggestion in quickSuggestions"
              :key="suggestion"
              @click="sendQuickQuestion(suggestion)"
              class="block w-full rounded-lg bg-white border border-gray-200 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 transition-colors text-left"
            >
              {{ suggestion }}
            </button>
          </div>
        </div>
      </div>

      <div v-for="(message, index) in messages" :key="index" class="flex" :class="message.role === 'user' ? 'justify-end' : 'justify-start'">
        <div
          class="max-w-[80%] rounded-lg px-4 py-3"
          :class="message.role === 'user' 
            ? 'bg-gradient-to-br from-purple-600 to-blue-600 text-white' 
            : 'bg-white border border-gray-200 text-gray-800 shadow-sm'"
        >
          <div class="text-sm font-medium whitespace-pre-wrap">{{ message.content }}</div>
          <div class="text-xs mt-1 opacity-70">
            {{ formatTime(message.timestamp) }}
          </div>
        </div>
      </div>

      <div v-if="isLoading" class="flex justify-start">
        <div class="max-w-[80%] rounded-lg bg-white border border-gray-200 px-4 py-3 shadow-sm">
          <div class="flex items-center gap-2">
            <div class="h-2 w-2 animate-bounce rounded-full bg-gray-400"></div>
            <div class="h-2 w-2 animate-bounce rounded-full bg-gray-400" style="animation-delay: 0.2s"></div>
            <div class="h-2 w-2 animate-bounce rounded-full bg-gray-400" style="animation-delay: 0.4s"></div>
          </div>
        </div>
      </div>
    </div>

    <!-- 입력 영역 -->
    <div class="border-t border-gray-100 bg-white p-4">
      <form @submit.prevent="sendMessage" class="flex gap-2">
        <input
          v-model="inputMessage"
          type="text"
          placeholder="포트폴리오에 대해 질문하세요..."
          class="flex-1 rounded-lg border border-gray-300 px-4 py-2 text-sm focus:border-purple-500 focus:outline-none focus:ring-2 focus:ring-purple-200"
          :disabled="isLoading"
        />
        <button
          type="submit"
          :disabled="!inputMessage.trim() || isLoading"
          class="rounded-lg bg-gradient-to-r from-purple-600 to-blue-600 px-4 py-2 text-sm font-bold text-white shadow-md transition-all hover:from-purple-700 hover:to-blue-700 hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <svg v-if="!isLoading" class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
          </svg>
          <div v-else class="h-5 w-5 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  portfolioData: {
    type: Object,
    required: true
  }
})

const isOpen = ref(false)
const messages = ref([])
const inputMessage = ref('')
const isLoading = ref(false)
const unreadCount = ref(0)

const quickSuggestions = [
  '내 포트폴리오 비중이 어때?',
  '어떤 종목이 좋을까?',
  '감정 점수는 어떤가?',
  '위험도는 어느 정도야?'
]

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
  unreadCount.value = 0 // 읽음 처리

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

const sendQuickQuestion = (question) => {
  inputMessage.value = question
  sendMessage()
}

const formatTime = (date) => {
  return new Date(date).toLocaleTimeString('ko-KR', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 모달이 닫히면 읽음 처리
watch(isOpen, (newVal) => {
  if (!newVal) {
    unreadCount.value = 0
  }
})
</script>

