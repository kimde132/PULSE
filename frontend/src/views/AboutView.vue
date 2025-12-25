<template>
  <div class="min-h-[calc(100vh-56px)] bg-white">
    <!-- Hero Section -->
    <section class="bg-gradient-to-br from-blue-50 via-white to-blue-50 py-20">
      <div class="mx-auto max-w-7xl px-6">
        <div class="text-center">
          <h1 class="mb-4 text-5xl font-bold tracking-tight text-gray-900">
            주식 시장의 <span class="text-blue-600">감정</span>을 읽다
          </h1>
          <p class="mx-auto mb-8 max-w-2xl text-xl text-gray-600">
            AI 기반 시장 감정 분석으로 더 스마트한 투자 결정을 내리세요
          </p>
          <div class="flex justify-center gap-4">
            <RouterLink
              :to="{ name: 'home' }"
              class="rounded-lg bg-blue-600 px-8 py-3 text-sm font-semibold text-white shadow-lg transition-all hover:bg-blue-700 hover:shadow-xl"
            >
              서비스 시작하기
            </RouterLink>
            <RouterLink
              :to="{ name: 'portfolio' }"
              class="rounded-lg border-2 border-blue-600 bg-white px-8 py-3 text-sm font-semibold text-blue-600 transition-all hover:bg-blue-50"
            >
              포트폴리오 보기
            </RouterLink>
          </div>
        </div>
      </div>
    </section>

    <!-- Features Section -->
    <section class="py-20">
      <div class="mx-auto max-w-7xl px-6">
        <div class="mb-16 text-center">
          <h2 class="mb-4 text-3xl font-bold text-gray-900">핵심 기능</h2>
          <p class="mx-auto max-w-2xl text-gray-600">
            다양한 데이터 소스를 통합 분석하여 시장의 진짜 감정을 파악합니다
          </p>
        </div>

        <div class="grid gap-8 md:grid-cols-2 lg:grid-cols-3">
          <!-- Feature 1 -->
          <div class="group rounded-xl border border-gray-200 bg-white p-8 shadow-sm transition-all hover:border-blue-300 hover:shadow-lg">
            <div class="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-blue-100 text-blue-600">
              <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
            <h3 class="mb-2 text-xl font-semibold text-gray-900">시장 감정 분석</h3>
            <p class="text-gray-600">
              유튜브, 뉴스, 커뮤니티 댓글 등 다양한 소스의 데이터를 지속적으로 수집하고 분석하여 시장의 감정 온도를 측정합니다.
            </p>
          </div>

          <!-- Feature 2 -->
          <div class="group rounded-xl border border-gray-200 bg-white p-8 shadow-sm transition-all hover:border-blue-300 hover:shadow-lg">
            <div class="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-blue-100 text-blue-600">
              <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <h3 class="mb-2 text-xl font-semibold text-gray-900">AI 기반 예측 모델</h3>
            <p class="text-gray-600">
              KoFinBERT 모델을 활용한 고도화된 자연어 처리로 시장 감정을 정확하게 예측하고 투자 인사이트를 제공합니다.
            </p>
          </div>

          <!-- Feature 3 -->
          <div class="group rounded-xl border border-gray-200 bg-white p-8 shadow-sm transition-all hover:border-blue-300 hover:shadow-lg">
            <div class="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-blue-100 text-blue-600">
              <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <h3 class="mb-2 text-xl font-semibold text-gray-900">종목별 상세 분석</h3>
            <p class="text-gray-600">
              관심 종목의 시장 온도, 뉴스 트렌드, 커뮤니티 반응을 한눈에 확인하고 데이터 기반 투자 결정을 내릴 수 있습니다.
            </p>
          </div>

          <!-- Feature 4 -->
          <div class="group rounded-xl border border-gray-200 bg-white p-8 shadow-sm transition-all hover:border-blue-300 hover:shadow-lg">
            <div class="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-blue-100 text-blue-600">
              <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
              </svg>
            </div>
            <h3 class="mb-2 text-xl font-semibold text-gray-900">맞춤형 포트폴리오 관리</h3>
            <p class="text-gray-600">
              보유 종목의 시장 감정 변화를 추적하고, 관심 종목을 관찰 목록에 추가하여 체계적으로 관리할 수 있습니다.
            </p>
          </div>

          <!-- Feature 5 -->
          <div class="group rounded-xl border border-gray-200 bg-white p-8 shadow-sm transition-all hover:border-blue-300 hover:shadow-lg">
            <div class="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-blue-100 text-blue-600">
              <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z" />
              </svg>
            </div>
            <h3 class="mb-2 text-xl font-semibold text-gray-900">시각화된 데이터</h3>
            <p class="text-gray-600">
              복잡한 시장 데이터를 직관적인 차트와 그래프로 제공하여 한눈에 파악할 수 있도록 구성했습니다.
            </p>
          </div>

          <!-- Feature 6 -->
          <div class="group rounded-xl border border-gray-200 bg-white p-8 shadow-sm transition-all hover:border-blue-300 hover:shadow-lg">
            <div class="mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-blue-100 text-blue-600">
              <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <h3 class="mb-2 text-xl font-semibold text-gray-900">자동 업데이트</h3>
            <p class="text-gray-600">
              시장이 움직이는 대로 데이터를 자동으로 수집하고 업데이트하여 최신 정보를 제공합니다.
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- How It Works Section -->
    <section class="bg-gray-50 py-20">
      <div class="mx-auto max-w-7xl px-6">
        <div class="mb-16 text-center">
          <h2 class="mb-4 text-3xl font-bold text-gray-900">작동 원리</h2>
          <p class="mx-auto max-w-2xl text-gray-600">
            다양한 데이터 소스를 통합하여 정확한 시장 감정을 분석합니다
          </p>
        </div>

        <div class="grid gap-12 md:grid-cols-3">
          <div class="text-center">
            <div class="mb-6 inline-flex h-16 w-16 items-center justify-center rounded-full bg-blue-600 text-2xl font-bold text-white">
              1
            </div>
            <h3 class="mb-3 text-xl font-semibold text-gray-900">데이터 수집</h3>
            <p class="text-gray-600">
              유튜브 영상, 네이버 뉴스, 토스 커뮤니티 등 다양한 소스에서 주식 관련 콘텐츠를 자동으로 수집합니다.
            </p>
          </div>

          <div class="text-center">
            <div class="mb-6 inline-flex h-16 w-16 items-center justify-center rounded-full bg-blue-600 text-2xl font-bold text-white">
              2
            </div>
            <h3 class="mb-3 text-xl font-semibold text-gray-900">AI 분석</h3>
            <p class="text-gray-600">
              KoFinBERT 모델을 통해 수집된 텍스트 데이터의 감정을 분석하고 시장 온도를 계산합니다.
            </p>
          </div>

          <div class="text-center">
            <div class="mb-6 inline-flex h-16 w-16 items-center justify-center rounded-full bg-blue-600 text-2xl font-bold text-white">
              3
            </div>
            <h3 class="mb-3 text-xl font-semibold text-gray-900">인사이트 제공</h3>
            <p class="text-gray-600">
              분석 결과를 직관적인 대시보드와 차트로 제공하여 투자 결정에 활용할 수 있습니다.
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="bg-gradient-to-r from-blue-600 to-blue-700 py-20">
      <div class="mx-auto max-w-4xl px-6 text-center">
        <h2 class="mb-4 text-3xl font-bold text-white">
          지금 바로 시작하세요
        </h2>
        <p class="mb-8 text-xl text-blue-100">
          AI 기반 시장 감정 분석으로 더 스마트한 투자를 경험해보세요
        </p>
        <div class="flex justify-center gap-4">
          <RouterLink
            :to="{ name: 'home' }"
            class="rounded-lg bg-white px-8 py-3 text-sm font-semibold text-blue-600 shadow-lg transition-all hover:bg-gray-100"
          >
            무료로 시작하기
          </RouterLink>
          <RouterLink
            :to="{ name: 'SignupView' }"
            class="rounded-lg border-2 border-white bg-transparent px-8 py-3 text-sm font-semibold text-white transition-all hover:bg-white/10"
          >
            회원가입
          </RouterLink>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { RouterLink } from 'vue-router'
</script>

<style scoped>
</style>