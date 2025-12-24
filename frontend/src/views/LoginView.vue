<template>
  <div class="auth-container">
    <div class="auth-card">
      <h1>MARKET PULSE</h1>
      <p class="subtitle">로그인하여 포트폴리오를 확인하세요</p>
      
      <form @submit.prevent="submitForm">
        <div class="input-group">
          <label for="username">아이디</label>
          <input 
            type="text" 
            id="username" 
            v-model.trim="username" 
            placeholder="아이디를 입력하세요"
            required
          >
        </div>

        <div class="input-group">
          <label for="password">비밀번호</label>
          <input 
            type="password" 
            id="password" 
            v-model.trim="password" 
            placeholder="비밀번호를 입력하세요"
            required
          >
        </div>

        <button type="submit" class="submit-btn">로그인</button>
      </form>

      <div class="signup-link">
        <p>계정이 없으신가요? 
          <RouterLink :to="{ name: 'SignupView' }">회원가입하기</RouterLink>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useCounterStore } from '@/stores/counter'
import { RouterLink } from 'vue-router'

const store = useCounterStore()
const username = ref('')
const password = ref('')

const submitForm = function () {
  const payload = {
    username: username.value,
    password: password.value
  }
  store.logIn(payload)
}
</script>

<style scoped>
/* SignupView와 동일한 스타일을 적용하여 통일감을 줍니다 */
.auth-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #f4f6f8;
}

.auth-card {
  background: white;
  padding: 2.5rem;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  width: 100%;
  max-width: 400px;
  text-align: center;
}

h1 {
  margin-bottom: 0.5rem;
  color: #333;
}

.subtitle {
  color: #666;
  margin-bottom: 2rem;
  font-size: 0.95rem;
}

.input-group {
  margin-bottom: 1.2rem;
  text-align: left;
}

.input-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 600;
  font-size: 0.9rem;
  color: #444;
}

.input-group input {
  width: 100%;
  padding: 0.8rem;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 1rem;
  transition: border-color 0.2s;
  box-sizing: border-box; /* 패딩 포함 크기 계산 */
}

.input-group input:focus {
  border-color: #0056b3;
  outline: none;
}

.submit-btn {
  width: 100%;
  padding: 1rem;
  background-color: #0056b3;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  font-weight: bold;
  cursor: pointer;
  margin-top: 0.5rem;
  transition: background-color 0.2s;
}

.submit-btn:hover {
  background-color: #004494;
}

.signup-link {
  margin-top: 1.5rem;
  font-size: 0.9rem;
  color: #666;
}

.signup-link a {
  color: #0056b3;
  text-decoration: none;
  font-weight: bold;
  margin-left: 0.3rem;
}

.signup-link a:hover {
  text-decoration: underline;
}
</style>