<template>
  <div class="container mt-5" style="max-width: 400px;">
    <h2 class="text-center mb-4">로그인</h2>
    
    <form @submit.prevent="handleLogin">
      <div class="mb-3">
        <label class="form-label">아이디</label>
        <input type="text" class="form-control" v-model="username">
      </div>
      <div class="mb-3">
        <label class="form-label">비밀번호</label>
        <input type="password" class="form-control" v-model="password">
      </div>
      <button type="submit" class="btn btn-primary w-100">로그인</button>
    </form>

    <div class="text-center mt-3">
      <p>아직 회원이 아니신가요? 
        <router-link to="/signup" class="text-decoration-none fw-bold text-primary">
          회원가입하기
        </router-link>
      </p>
    </div>
  </div>
</template>


<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';

const username = ref('');
const password = ref('');
const router = useRouter();

const handleLogin = async () => {
  try {
    const response = await axios.post('http://localhost:8000/accounts/login/', {
      username: username.value,
      password: password.value
    });

    const nickname = response.data.user.nickname || response.data.user.username;

    // 로컬 스토리지 저장
    localStorage.setItem('token', response.data.access); // App.vue와 키값 통일
    localStorage.setItem('nickname', nickname);
    localStorage.setItem('userId', response.data.user.id);
    
    alert(`${nickname}님 환영합니다!`);

    // [핵심] 로그인 성공 신호를 전역으로 보냄
    window.dispatchEvent(new Event('login-event'));

    await router.push({ name: 'home' });
  } catch (error) {
    console.error("로그인 에러:", error);
    alert('로그인에 실패했습니다.');
  }
};
</script>