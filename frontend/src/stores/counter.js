// frontend/src/stores/counter.js

import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import { useRouter } from 'vue-router'

export const useCounterStore = defineStore('counter', () => {
  const router = useRouter()
  
  // 1. State: 토큰과 사용자 정보
  const token = ref(localStorage.getItem('token'))
  const user = ref(null) // 유저 정보 (나중에 필요하면 사용)

  // 2. Getters: 로그인 여부 확인
  const isLogin = computed(() => {
    return token.value !== null
  })

  const API_URL = 'http://127.0.0.1:8000'

  // 3. Actions
  
  // [회원가입]
  const signUp = function (payload) {
    axios({
      method: 'post',
      url: `${API_URL}/api/accounts/signup/`,
      data: payload
    })
      .then((res) => {
        console.log('회원가입 완료! 토큰 발급됨:', res.data)
        
        // 1. 서버가 보내준 토큰을 바로 저장 (자동 로그인 효과)
        const newToken = res.data.key
        token.value = newToken
        localStorage.setItem('token', newToken)
        
        alert('환영합니다! 회원가입과 동시에 로그인되었습니다.')
        
        // 2. 메인 페이지(home)로 바로 이동
        // (주의: router/index.js에 'home'이라는 name이 있어야 함)
        router.push({ name: 'OnboardingView' }) 
      })
      .catch((err) => {
        console.log('회원가입 에러:', err)
        // 에러 내용을 구체적으로 보여주기
        const errorMsg = err.response?.data 
          ? JSON.stringify(err.response.data) 
          : '알 수 없는 오류가 발생했습니다.'
        alert(`회원가입 실패: ${errorMsg}`)
      })
  }

  // [로그인]
  // [로그인]
  const logIn = function (payload) {
    axios({
      method: 'post',
      url: `${API_URL}/api/accounts/login/`,
      data: payload
    })
      .then((res) => {
        const newToken = res.data.key
        
        // ▼ 수정된 부분: store.token이 아니라 token.value로 변경
        token.value = newToken 
        localStorage.setItem('token', newToken)
        
        console.log('로그인 성공! 페이지 이동 중...')
        
        // 이동하려는 페이지 이름(name)이 router/index.js에 있는지 꼭 확인!
        // 예: 'home' 또는 'ArticleView' 등
        router.push({ name: 'home' }) 
      })
      .catch((err) => {
        console.log(err)
        alert('로그인 실패: 아이디와 비밀번호를 확인해주세요.')
      })
  }

  // [로그아웃]
  const logOut = function () {
    token.value = null
    localStorage.removeItem('token')
    router.push({ name: 'LogInView' })
  }

  return { token, isLogin, signUp, logIn, logOut, API_URL }
})