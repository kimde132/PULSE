<template>
  <header class="w-full border-b bg-white">
    <nav class="flex h-14 w-full items-center justify-between px-8">
      <!-- Brand -->
      <RouterLink :to="{ name: 'home' }" class="flex items-center gap-2">
        <img :src="logoUrl" alt="Pulse" class="h-6 w-6" />
        <span class="text-lg font-semibold tracking-tight text-gray-900">Pulse</span>
      </RouterLink>

      <!-- Right -->
      <div class="flex items-center gap-5">
        <!-- Primary menu -->
        <RouterLink
          v-for="item in navItems"
          :key="item.label"
          :to="item.to"
          class="text-sm font-medium text-gray-700 hover:text-blue-600"
          active-class="text-blue-600"
        >
          {{ item.label }}
        </RouterLink>

        <div class="mx-2 h-5 w-px bg-gray-200" />

        <!-- Auth area -->
        <template v-if="store.isLogin">
          <!-- <RouterLink
            :to="{ name: 'mypage' }"
            class="text-sm font-medium text-gray-700 hover:text-blue-600"
            active-class="text-blue-600"
          >
            마이페이지
          </RouterLink> -->

          <button
            type="button"
            class="text-sm font-medium text-gray-700 hover:text-red-600"
            @click="store.logOut"
          >
            로그아웃
          </button>
        </template>

        <template v-else>
          <RouterLink
            :to="{ name: 'LoginView' }"
            class="text-sm font-medium text-gray-700 hover:text-red-600"
          >
            로그인
          </RouterLink>
        </template>
      </div>
    </nav>
  </header>
</template>

<script setup>
import { ref, computed } from "vue"
import logoUrl from "@/assets/logo.svg"
import { useCounterStore } from '@/stores/counter'

const store = useCounterStore()

const navItems = computed(() => {
  const items = [
    { label: "서비스 소개", to: { name: "about" } },
    { label: "홈", to: { name: "home" } },
    { label: "포트폴리오", to: { name: "portfolio" } },
  ]
  
  // 관리자만 관리자 메뉴 표시
  if (store.isAdmin) {
    items.push({ label: "관리자", to: { name: "admin" } })
  }
  
  return items
})

// TODO: 나중에 Pinia auth store로 교체
const isLoggedIn = ref(false)

const onLogout = () => {
  isLoggedIn.value = false
}
</script>
