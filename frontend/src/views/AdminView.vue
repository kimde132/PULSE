<template>
  <div class="min-h-[calc(100vh-56px)] bg-gradient-to-br from-blue-50 via-white to-blue-50">
    <div class="mx-auto max-w-7xl px-6 py-10">
      <!-- Header Section -->
      <div class="mb-8">
        <div class="flex items-center justify-between">
          <div>
            <h1 class="text-3xl font-bold tracking-tight text-gray-900">
              <span class="text-blue-600">관리자</span> 페이지
            </h1>
            <p class="mt-2 text-sm text-gray-600">
              데이터 수집 실행단위 관리
            </p>
            <div v-if="stats" class="mt-3 flex items-center gap-4 text-xs text-gray-500">
              <span>최근 24시간: 실행 {{ stats.recent_runs }}건</span>
              <span>•</span>
              <span>영상 {{ stats.recent_videos }}개</span>
              <span>•</span>
              <span>뉴스 {{ stats.recent_news }}개</span>
            </div>
          </div>
          <div class="flex items-center gap-4">
            <button
              @click="triggerCrawling"
              :disabled="isTriggering"
              class="flex items-center gap-2 rounded-lg px-5 py-2.5 text-sm font-bold text-white shadow-md transition-all hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
              :class="isRunning 
                ? 'bg-gradient-to-r from-red-600 to-red-700 hover:from-red-700 hover:to-red-800' 
                : 'bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800'"
            >
              <svg v-if="!isTriggering && !isRunning" class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
              <svg v-else-if="!isTriggering && isRunning" class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 10a1 1 0 011-1h4a1 1 0 011 1v4a1 1 0 01-1 1h-4a1 1 0 01-1-1v-4z" />
              </svg>
              <div v-else class="h-5 w-5 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
              <span>{{ isTriggering ? '처리 중...' : (isRunning ? '수집 중단' : '데이터 수집 실행') }}</span>
            </button>
            <div class="flex items-center gap-2 rounded-lg bg-white px-4 py-2 shadow-sm">
              <svg class="h-5 w-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span class="text-sm font-semibold text-gray-700">총 {{ runs.length }}건</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Error Message -->
      <div v-if="error" class="mb-6 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700 shadow-sm">
        <div class="flex items-center gap-2">
          <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          {{ error }}
        </div>
      </div>

      <!-- Trigger Message -->
      <div v-if="triggerMessage" class="mb-6 rounded-xl border p-4 text-sm shadow-sm"
        :class="triggerMessage.type === 'success' 
          ? 'border-emerald-200 bg-emerald-50 text-emerald-700' 
          : 'border-rose-200 bg-rose-50 text-rose-700'">
        <div class="flex items-center gap-2">
          <svg v-if="triggerMessage.type === 'success'" class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <svg v-else class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          {{ triggerMessage.text }}
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="isLoading" class="flex items-center justify-center py-20">
        <div class="text-center">
          <div class="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent"></div>
          <p class="mt-4 text-sm text-gray-600">데이터를 불러오는 중...</p>
        </div>
      </div>

      <!-- Runs Table -->
      <div v-else class="rounded-xl border border-gray-200 bg-white shadow-lg">
        <div class="border-b border-gray-100 bg-gradient-to-r from-blue-50 to-white px-6 py-5">
          <div class="flex items-center gap-3">
            <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-600">
              <svg class="h-5 w-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
            <div>
              <h2 class="text-lg font-bold text-gray-900">실행단위 목록</h2>
              <p class="text-xs text-gray-500">데이터 수집 실행 이력</p>
            </div>
          </div>
        </div>

        <div class="overflow-x-auto">
          <table class="w-full text-left">
            <thead class="bg-gray-50 text-xs font-semibold text-gray-600">
              <tr class="border-b border-gray-100">
                <th class="px-6 py-4 font-semibold">실행 ID</th>
                <th class="px-6 py-4 font-semibold">소스 타입</th>
                <th class="px-6 py-4 font-semibold">수집 시각</th>
                <th class="px-6 py-4 font-semibold">상태</th>
                <th class="px-6 py-4 font-semibold text-right">총 수집</th>
                <th class="px-6 py-4 font-semibold text-right">저장</th>
                <th class="px-6 py-4 font-semibold text-right">필터링</th>
              </tr>
            </thead>

            <tbody class="text-sm">
              <tr
                v-for="run in runs"
                :key="run.run_id"
                class="border-b border-gray-50 transition-all hover:bg-blue-50/50 hover:shadow-sm cursor-pointer"
                @click="viewDetail(run.run_id)"
              >
                <td class="px-6 py-4 font-bold text-gray-900">
                  #{{ run.run_id }}
                </td>

                <td class="px-6 py-4">
                  <span class="inline-flex items-center gap-1.5 rounded-lg px-3 py-1 text-xs font-semibold"
                    :class="getSourceTypeClass(run.source_type)">
                    <span>{{ run.source_type_display }}</span>
                  </span>
                </td>

                <td class="px-6 py-4 text-gray-700">
                  {{ formatDate(run.collected_at) }}
                </td>

                <td class="px-6 py-4">
                  <span class="inline-flex items-center gap-1.5 rounded-lg px-3 py-1 text-xs font-bold text-white"
                    :class="getStatusClass(run.status)">
                    {{ run.status_display }}
                  </span>
                </td>

                <td class="px-6 py-4 text-right font-semibold text-gray-900">
                  {{ run.total_fetched.toLocaleString() }}
                </td>

                <td class="px-6 py-4 text-right font-semibold text-emerald-600">
                  {{ run.saved_count.toLocaleString() }}
                </td>

                <td class="px-6 py-4 text-right font-semibold text-gray-500">
                  {{ run.filtered_count.toLocaleString() }}
                </td>
              </tr>

              <tr v-if="!isLoading && runs.length === 0">
                <td colspan="7" class="px-6 py-12 text-center text-sm text-gray-500">
                  <svg class="mx-auto h-12 w-12 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
                  </svg>
                  실행 이력이 없습니다.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const runs = ref([])
const isLoading = ref(false)
const error = ref(null)
const isTriggering = ref(false)
const isRunning = ref(false)
const triggerMessage = ref(null)
const stats = ref(null)

const fetchRuns = async () => {
  isLoading.value = true
  error.value = null
  
  try {
    const response = await fetch('http://127.0.0.1:8000/integrations/api/runs/')
    if (!response.ok) {
      throw new Error('데이터를 불러오는데 실패했습니다.')
    }
    const data = await response.json()
    runs.value = data
  } catch (e) {
    error.value = e.message || '오류가 발생했습니다.'
    console.error('Error fetching runs:', e)
  } finally {
    isLoading.value = false
  }
}

const fetchStats = async () => {
  try {
    const response = await fetch('http://127.0.0.1:8000/integrations/api/stats/')
    if (response.ok) {
      const data = await response.json()
      stats.value = data
    }
  } catch (e) {
    console.error('Error fetching stats:', e)
  }
}

const fetchCollectionStatus = async () => {
  try {
    const response = await fetch('http://127.0.0.1:8000/integrations/api/collection-status/')
    if (response.ok) {
      const data = await response.json()
      isRunning.value = data.is_running || false
    }
  } catch (e) {
    console.error('Error fetching collection status:', e)
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('ko-KR', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

const getSourceTypeClass = (sourceType) => {
  const classes = {
    'TOSS': 'bg-purple-100 text-purple-700',
    'YOUTUBE': 'bg-red-100 text-red-700',
    'NAVER': 'bg-green-100 text-green-700',
    'TOSS_AND_YOUTUBE': 'bg-blue-100 text-blue-700',
  }
  return classes[sourceType] || 'bg-gray-100 text-gray-700'
}

const getStatusClass = (status) => {
  if (status === 'SUCCESS') {
    return 'bg-emerald-500'
  } else {
    return 'bg-red-500'
  }
}

const viewDetail = (runId) => {
  // 상세 페이지로 이동하거나 모달 표시
  console.log('View detail for run:', runId)
}

const triggerCrawling = async () => {
  if (isTriggering.value) return
  
  isTriggering.value = true
  triggerMessage.value = null
  
  try {
    const response = await fetch('http://127.0.0.1:8000/integrations/api/trigger-crawling/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      }
    })
    
    const data = await response.json()
    
    if (data.success) {
      isRunning.value = data.is_running || false
      triggerMessage.value = { type: 'success', text: data.message }
      // 3초 후 목록 새로고침
      setTimeout(() => {
        fetchRuns()
        fetchCollectionStatus()
        triggerMessage.value = null
      }, 3000)
    } else {
      triggerMessage.value = { type: 'error', text: data.error || '실행 중 오류가 발생했습니다.' }
      isRunning.value = false
    }
  } catch (e) {
    triggerMessage.value = { type: 'error', text: e.message || '실행 중 오류가 발생했습니다.' }
    isRunning.value = false
    console.error('Error triggering crawling:', e)
  } finally {
    isTriggering.value = false
  }
}

// 자동 새로고침 (30초마다)
let refreshInterval = null

onMounted(() => {
  fetchRuns()
  fetchStats()
  fetchCollectionStatus()
  // 30초마다 자동 새로고침
  refreshInterval = setInterval(() => {
    fetchRuns()
    fetchStats()
    fetchCollectionStatus()
  }, 30000)
})

onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})
</script>

