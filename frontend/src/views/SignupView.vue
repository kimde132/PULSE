<template>
  <div class="auth-container">
    <div class="auth-card">
      <h1>MARKET PULSE</h1>
      <p class="subtitle">나만의 포트폴리오 관리를 시작하세요</p>
      
      <form @submit.prevent="submitForm">
        <div class="input-group">
          <label for="username">아이디</label>
          <input type="text" id="username" v-model.trim="username" placeholder="아이디 입력">
        </div>

        <div class="input-group">
          <label for="password">비밀번호</label>
          <input type="password" id="password" v-model.trim="password" placeholder="비밀번호 입력">
        </div>

        <div class="input-group">
          <label for="passwordConfirm">비밀번호 확인</label>
          <input type="password" id="passwordConfirm" v-model.trim="passwordConfirm" placeholder="비밀번호 재입력">
        </div>

        <button type="submit" class="submit-btn">회원가입</button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useCounterStore } from '@/stores/counter'

const store = useCounterStore()
const username = ref(null)
const password = ref(null)
const passwordConfirm = ref(null)

const submitForm = function () {
  if (password.value !== passwordConfirm.value) {
    alert('비밀번호가 일치하지 않습니다.')
    return
  }
  
  const payload = {
    username: username.value,
    password1: password.value,
    password2: passwordConfirm.value // dj-rest-auth는 password2 필드 필요
  }
  store.signUp(payload)
}
</script>

<style scoped>
/* 간단한 스타일링 */
.auth-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #f4f6f8;
}
.auth-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  width: 100%;
  max-width: 400px;
  text-align: center;
}
.input-group {
  margin-bottom: 1rem;
  text-align: left;
}
.input-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: bold;
  font-size: 0.9rem;
}
.input-group input {
  width: 100%;
  padding: 0.8rem;
  border: 1px solid #ddd;
  border-radius: 6px;
}
.submit-btn {
  width: 100%;
  padding: 1rem;
  background-color: #0056b3; /* 메인 컬러로 변경 가능 */
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  cursor: pointer;
  margin-top: 1rem;
}
.submit-btn:hover {
  background-color: #004494;
}
</style>