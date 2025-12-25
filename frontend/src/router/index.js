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

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/about', name: 'about', component: AboutView },
    { path: '/portfolio', name: 'portfolio', component: PortfolioView },
    { path: '/login', name: 'LoginView', component: LoginView },
    { path: '/mypage', name: 'mypage', component: MyPageView },
    { path: '/signup', name: 'SignupView',component: SignupView },
    { path: '/welcome', name: 'OnboardingView', component: OnboardingView },
    { path: '/portfolio/edit', name: 'PortfolioEdit', component: PortfolioEditView, meta: { requiresAuth: true } },
    { path: '/admin', name: 'admin', component: AdminView },

    // ✅ 종목 디테일
    { path: '/stocks/:code', name: 'stockDetail', component: StockDetailView, props: true },
  ],
})

export default router
