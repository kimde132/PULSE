import { createRouter, createWebHistory } from 'vue-router'

// Views
import HomeView from '@/views/HomeView.vue'
import AboutView from '@/views/AboutView.vue'
import PortfolioView from '@/views/PortfolioView.vue'
import LoginView from '@/views/LoginView.vue'
import SignupView from '@/views/SignupView.vue'
import MyPageView from '@/views/MyPageView.vue'
import StockDetailView from '@/views/StockDetailView.vue'
import OnboardingView from '../views/OnboardingView.vue'
import PortfolioEditView from '@/views/PortfolioEditView.vue'
import AdminView from '@/views/AdminView.vue'

import { useCounterStore } from '@/stores/counter'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/about', name: 'about', component: AboutView },
    { path: '/portfolio', name: 'portfolio', component: PortfolioView, meta: { requiresAuth: true } },
    { path: '/login', name: 'LoginView', component: LoginView },
    { path: '/mypage', name: 'mypage', component: MyPageView },
    { path: '/signup', name: 'SignupView',component: SignupView },
    { path: '/welcome', name: 'OnboardingView', component: OnboardingView },
    { path: '/portfolio/edit', name: 'PortfolioEdit', component: PortfolioEditView, meta: { requiresAuth: true } },
    { path: '/admin', name: 'admin', component: AdminView, meta: { requiresAuth: true, requiresAdmin: true } },

    // ✅ 종목 디테일
    { path: '/stocks/:code', name: 'stockDetail', component: StockDetailView, props: true },
  ],
})

// 네비게이션 가드
router.beforeEach((to, from, next) => {
  const counterStore = useCounterStore()
  
  // 인증이 필요한 페이지인지 확인
  if (to.matched.some(record => record.meta.requiresAuth)) {
    if (!counterStore.isLogin) {
      // 로그인하지 않은 경우 로그인 페이지로 리다이렉트
      next({ name: 'LoginView', query: { redirect: to.fullPath } })
      return
    }
    
    // 관리자 권한이 필요한 페이지인지 확인
    if (to.matched.some(record => record.meta.requiresAdmin)) {
      if (!counterStore.isAdmin) {
        // 관리자가 아닌 경우 홈으로 리다이렉트
        alert('관리자만 접근할 수 있습니다.')
        next({ name: 'home' })
        return
      }
    }
  }
  
  next()
})

export default router
