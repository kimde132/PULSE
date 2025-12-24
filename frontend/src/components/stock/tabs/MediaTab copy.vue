<template>
  <div v-if="!stock" class="text-sm text-gray-500">
    종목 정보를 불러오는 중...
  </div>

  <div v-else class="grid grid-cols-1 gap-6 lg:grid-cols-2">
    <!-- YouTube -->
    <section>
      <div class="mb-3 text-base font-semibold text-gray-900">YouTube</div>

      <div class="space-y-3">
        <article
          v-for="v in media.youtube"
          :key="v.id"
          class="flex gap-3 rounded-2xl border p-3 hover:bg-slate-50"
        >
          <div class="h-16 w-28 shrink-0 rounded-xl bg-slate-200"></div>

          <div class="min-w-0">
            <div class="truncate text-sm font-semibold text-gray-900">
              {{ v.title }}
            </div>
            <div class="mt-1 text-xs text-gray-500">
              {{ v.channel }} · {{ v.meta }}
            </div>
          </div>
        </article>

        <div v-if="media.youtube.length === 0" class="rounded-xl bg-slate-50 p-4 text-sm text-gray-500">
          YouTube 데이터가 없습니다. (목업)
        </div>
      </div>
    </section>

    <!-- News -->
    <section>
      <div class="mb-3 text-base font-semibold text-gray-900">뉴스</div>

      <div class="space-y-3">
        <article
          v-for="n in media.news"
          :key="n.id"
          class="rounded-2xl border p-3 hover:bg-slate-50"
        >
          <div class="text-sm font-semibold text-gray-900">
            {{ n.title }}
          </div>
          <div class="mt-1 text-xs text-gray-500">
            {{ n.source }} · {{ n.meta }}
          </div>
        </article>

        <div v-if="media.news.length === 0" class="rounded-xl bg-slate-50 p-4 text-sm text-gray-500">
          뉴스 데이터가 없습니다. (목업)
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed } from "vue"
import { useStockStore } from "@/stores/stock"

const props = defineProps({
  stock: { type: Object, default: null },
})

const stockStore = useStockStore()

const media = computed(() => {
  const code = String(props.stock?.code ?? "")
  return stockStore.getMedia(code)
})
</script>
