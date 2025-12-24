<template>
  <div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
    <section>
      <div class="mb-3 text-base font-semibold text-gray-900">YouTube</div>

      <div class="space-y-3">
        <article
          v-for="v in youtubeList"
          :key="v.video_id"
          class="flex gap-3 rounded-2xl border p-3 hover:bg-slate-50 transition cursor-pointer"
          @click="openLink(v.url)"
        >
          <img 
            v-if="v.thumbnail" 
            :src="v.thumbnail" 
            class="h-16 w-28 shrink-0 rounded-xl object-cover bg-slate-200"
            alt="thumbnail"
          />
          <div v-else class="h-16 w-28 shrink-0 rounded-xl bg-slate-200"></div>

          <div class="min-w-0 flex flex-col justify-center">
            <div class="truncate text-sm font-semibold text-gray-900">
              {{ v.title }}
            </div>
            <div class="mt-1 text-xs text-gray-500">
              {{ formatDate(v.published_at) }}
            </div>
          </div>
        </article>

        <div v-if="youtubeList.length === 0" class="rounded-xl bg-slate-50 p-4 text-sm text-gray-500">
          관련 YouTube 영상이 없습니다.
        </div>
      </div>
    </section>

    <section>
      <div class="mb-3 text-base font-semibold text-gray-900">뉴스</div>
      <div class="rounded-xl bg-slate-50 p-4 text-sm text-gray-500">
        뉴스 데이터 API 연결 예정
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed } from "vue"
import { useStockStore } from "@/stores/stock"

const stockStore = useStockStore()

// 스토어에 저장된 유튜브 목록 가져오기
const youtubeList = computed(() => stockStore.youtubeVideos)

const openLink = (url) => {
  if (url) window.open(url, '_blank')
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString()
}
</script>