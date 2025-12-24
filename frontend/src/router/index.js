import { createRouter, createWebHistory } from 'vue-router'

// Views
import HomeView from '@/views/HomeView.vue'
import AboutView from '@/views/AboutView.vue'
import PortfolioView from '@/views/PortfolioView.vue'
import LoginView from '@/views/LoginView.vue'
import MyPageView from '@/views/MyPageView.vue'
import StockDetailView from '@/views/StockDetailView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/about', name: 'about', component: AboutView },
    { path: '/portfolio', name: 'portfolio', component: PortfolioView },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/mypage', name: 'mypage', component: MyPageView },

    // ✅ 종목 디테일
    { path: '/stocks/:code', name: 'stockDetail', component: StockDetailView, props: true },
  ],
})

export default router
