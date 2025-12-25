// frontend/src/stores/counter.js

import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'
import { useRouter } from 'vue-router'

export const useCounterStore = defineStore('counter', () => {
  const router = useRouter()
  
  // 1. State: 토큰과 사용자 정보
  const token = ref(localStorage.getItem('token'))
  const user = ref({
    username: localStorage.getItem('username') || 'Guest',
    is_staff: localStorage.getItem('is_staff') === 'true' || false,
    is_superuser: localStorage.getItem('is_superuser') === 'true' || false
  }) // 유저 정보

  // 2. Getters: 로그인 여부 확인
  const isLogin = computed(() => {
    return token.value !== null
  })

  // 관리자 여부 확인
  const isAdmin = computed(() => {
    return user.value.is_staff || user.value.is_superuser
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
        const username = payload.username || 'Guest'
        
        token.value = newToken
        localStorage.setItem('token', newToken)
        
        // 유저 정보 저장
        user.value = { username: username }
        localStorage.setItem('username', username)
        
        // 사용자 정보 가져오기 (관리자 권한 확인)
        fetchUserInfo(newToken)
        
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
  const logIn = function (payload) {
    axios({
      method: 'post',
      url: `${API_URL}/api/accounts/login/`,
      data: payload
    })
      .then((res) => {
        const newToken = res.data.key
        const username = payload.username || 'Guest'
        
        // ▼ 수정된 부분: store.token이 아니라 token.value로 변경
        token.value = newToken 
        localStorage.setItem('token', newToken)
        
        // 유저 정보 저장
        user.value = { username: username }
        localStorage.setItem('username', username)
        
        // 사용자 정보 가져오기 (관리자 권한 확인)
        fetchUserInfo(newToken)
        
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

  // [사용자 정보 가져오기]
  const fetchUserInfo = async function (authToken = null) {
    const tokenToUse = authToken || token.value
    if (!tokenToUse) return

    try {
      const res = await axios.get(`${API_URL}/api/accounts/user/`, {
        headers: { Authorization: `Token ${tokenToUse}` }
      })
      
      user.value = {
        username: res.data.username || user.value.username,
        is_staff: res.data.is_staff || false,
        is_superuser: res.data.is_superuser || false
      }
      
      localStorage.setItem('username', user.value.username)
      localStorage.setItem('is_staff', String(user.value.is_staff))
      localStorage.setItem('is_superuser', String(user.value.is_superuser))
    } catch (err) {
      console.error('사용자 정보 가져오기 실패:', err)
    }
  }

  // [로그아웃]
  const logOut = function () {
    token.value = null
    user.value = { username: 'Guest', is_staff: false, is_superuser: false }
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    localStorage.removeItem('is_staff')
    localStorage.removeItem('is_superuser')
    router.push({ name: 'home' })
  }

  // 앱 시작 시 저장된 토큰이 있으면 사용자 정보 가져오기
  if (token.value) {
    fetchUserInfo()
  }

  return { token, user, isLogin, isAdmin, signUp, logIn, logOut, fetchUserInfo, API_URL }
})