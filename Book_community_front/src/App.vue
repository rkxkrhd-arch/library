<template>
  <div id="app">
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
      <div class="container">
        <router-link class="navbar-brand fw-bold" to="/">AI Book 커뮤니티</router-link>
        <div class="navbar-nav ms-auto flex-row">
          <template v-if="!isLoggedIn">
            <router-link class="nav-link px-3" to="/login">로그인</router-link>
            <router-link class="nav-link px-3" to="/signup">회원가입</router-link>
          </template>
          <template v-else>
            <router-link class="nav-link px-3" to="/mypage">마이페이지</router-link>
            <button class="nav-link px-3 btn btn-link text-decoration-none" @click="logout">로그아웃</button>
          </template>
        </div>
      </div>
    </nav>
    <router-view />
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const isLoggedIn = ref(false);

const checkLoginStatus = () => {
  isLoggedIn.value = !!localStorage.getItem('token');
};

const logout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('nickname');
  localStorage.removeItem('userId');
  isLoggedIn.value = false;
  alert('로그아웃 되었습니다.');
  router.push('/');
};

onMounted(() => {
  checkLoginStatus();
  // 로그인 이벤트 리스너 등록
  window.addEventListener('login-event', checkLoginStatus);
});

onUnmounted(() => {
  // 컴포넌트 파괴 시 리스너 제거
  window.removeEventListener('login-event', checkLoginStatus);
});
</script>