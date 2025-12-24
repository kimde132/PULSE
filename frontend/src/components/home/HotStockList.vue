<template>
  <section class="rounded-2xl border bg-white p-5 shadow-sm">
    <div class="mb-4 flex items-center justify-between">
      <h2 class="text-base font-semibold text-gray-900">오늘의 핫 종목</h2>
      <div class="text-xs text-gray-500">기준: 댓글 수</div>
    </div>

    <div class="space-y-4">
      <article
        v-for="item in items"
        :key="item.code"
        class="cursor-pointer rounded-2xl border bg-white p-4 shadow-sm transition hover:shadow"
        @click="goDetail(item.code)"
      >
        <div class="flex items-start justify-between gap-3">
          <div class="min-w-0">
            <div class="text-lg font-semibold text-gray-900">{{ item.name }}</div>
            <div class="text-sm text-gray-500">댓글 {{ formatCount(item.comments) }}</div>
            <p class="mt-2 line-clamp-2 text-sm text-gray-700">
              {{ item.summary }}
            </p>
          </div>

          <div class="shrink-0">
            <div class="flex h-12 w-12 items-center justify-center rounded-full bg-blue-600 text-white font-semibold">
              {{ Number(item.score).toFixed(1) }}
            </div>
          </div>
        </div>
      </article>

      <div v-if="items.length === 0" class="rounded-xl bg-slate-50 p-4 text-sm text-gray-500">
        핫 종목이 없습니다.
      </div>
    </div>
  </section>
</template>

<script setup>
  import { useRouter } from "vue-router"

  const router = useRouter()

  defineProps({
    items: { type: Array, required: true },
    formatCount: { type: Function, required: true },
  })

  const goDetail = (code) => {
    router.push({ name: "stockDetail", params: { code } })
  }
</script>
