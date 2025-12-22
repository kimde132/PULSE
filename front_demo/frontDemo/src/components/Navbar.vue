<template>
  <header class="sticky top-0 z-30 border-b border-slate-200/70 bg-white/70 backdrop-blur">
    <div class="mx-auto max-w-6xl px-6 py-4 flex items-center justify-between">
      <RouterLink to="/" class="flex items-center gap-3">
        <div class="h-8 w-8 rounded-xl bg-blue-600/10 flex items-center justify-center">
          <div class="h-4 w-4 rounded bg-blue-600" />
        </div>
        <div class="text-xl font-extrabold tracking-tight text-slate-900">
          MarketPulse
        </div>
      </RouterLink>

      <nav class="flex items-center gap-1">
        <NavLink to="/">Home</NavLink>
        <NavLink to="/detail/005930">Detail</NavLink>
        <NavLink to="/mypage">My 페이지</NavLink>

        <button class="ml-2 px-3 py-2 rounded-lg text-sm font-medium text-slate-600 hover:text-slate-900">
          로그인
        </button>
      </nav>
    </div>
  </header>
</template>

<script setup>
import { RouterLink } from "vue-router";

const NavLink = {
  props: { to: String },
  template: `
    <RouterLink
      :to="to"
      class="px-3 py-2 rounded-lg text-sm font-medium text-slate-600 hover:text-slate-900"
      active-class="text-blue-600"
    >
      <slot />
    </RouterLink>
  `,
};
</script>
