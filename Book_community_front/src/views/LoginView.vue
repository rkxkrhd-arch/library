<template>
  <div class="container mt-5" style="max-width: 420px;">
    <div class="text-center mb-4">
      <div class="display-5">📖</div>
      <h2 class="fw-bold mb-1">다시 오셨군요!</h2>
      <p class="text-muted">AI Book 커뮤니티에 로그인하세요</p>
    </div>

    <div class="card p-4">
      <form @submit.prevent="handleLogin">
        <div class="mb-3">
          <label class="form-label">아이디</label>
          <input type="text" class="form-control" v-model="username" placeholder="아이디를 입력하세요">
        </div>
        <div class="mb-4">
          <label class="form-label">비밀번호</label>
          <input type="password" class="form-control" v-model="password" placeholder="비밀번호를 입력하세요">
        </div>
        <button type="submit" class="btn btn-primary w-100 btn-lg">로그인</button>
      </form>
    </div>

    <div class="text-center mt-3">
      <p class="text-muted">아직 회원이 아니신가요?
        <router-link to="/signup" class="fw-bold">회원가입하기</router-link>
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
    localStorage.setItem('access_token', response.data.access); // App.vue와 키값 통일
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