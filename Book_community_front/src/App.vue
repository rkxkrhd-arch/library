<template>
  <div id="app">
    <nav class="app-navbar navbar navbar-expand-lg mb-4">
      <div class="container">
        <router-link class="brand" to="/">
          <span>📖</span> 도서 창작 커뮤니티
        </router-link>

        <button
          class="navbar-toggler border-0"
          type="button"
          @click="menuOpen = !menuOpen"
          aria-label="메뉴 토글"
        >
          <i class="bi bi-list fs-3"></i>
        </button>

        <div class="collapse navbar-collapse" :class="{ show: menuOpen }">
          <!-- 주요 기능 메뉴 -->
          <div class="navbar-nav mx-lg-auto gap-1 my-2 my-lg-0" @click="menuOpen = false">
            <router-link class="nav-link" to="/books">🔎 도서찾기</router-link>
            <router-link class="nav-link" to="/event">🎁 이벤트</router-link>
            <router-link class="nav-link" to="/articles">💬 커뮤니티</router-link>
            <router-link class="nav-link" to="/chatbot">✒️ 창작지원 AI</router-link>
            <router-link class="nav-link" to="/shop">🏬 상점</router-link>
          </div>

          <!-- 인증 영역 -->
          <div class="navbar-nav flex-row align-items-lg-center gap-2" @click="menuOpen = false">
            <template v-if="!isLoggedIn">
              <router-link class="nav-link auth-link" to="/login">로그인</router-link>
              <router-link class="btn btn-primary btn-sm" to="/signup">회원가입</router-link>
            </template>
            <template v-else>
              <router-link class="point-pill" to="/event" title="포인트 적립하러 가기">
                🪙 {{ points }} pt
              </router-link>
              <router-link class="nav-link auth-link" to="/mypage">
                <i class="bi bi-person-circle"></i>
                {{ nickname || '마이페이지' }}
              </router-link>
              <button class="btn btn-outline-primary btn-sm" @click="logout">로그아웃</button>
            </template>
          </div>
        </div>
      </div>
    </nav>

    <router-view />
  </div>
</template>
<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import api from '@/api'; // ⭐️ 일반 axios 대신 우리가 만든 api 가져오기

const router = useRouter();
const isLoggedIn = ref(false);
const nickname = ref('');
const points = ref(0);
const menuOpen = ref(false);

// ⭐️ async를 붙여서 비동기 통신이 가능하게 만듭니다.
const checkLoginStatus = async () => {
  isLoggedIn.value = !!localStorage.getItem('access_token');
  nickname.value = localStorage.getItem('nickname') || '';
  
  if (isLoggedIn.value) {
    try {
      // ⭐️ 핵심: 로그인된 상태라면 백엔드에서 진짜 내 정보를 가져옵니다!
      const res = await api.get('/accounts/user/');
      points.value = res.data.points ?? 0;
      localStorage.setItem('points', points.value); // 최신화된 포인트를 주머니에도 저장
    } catch (error) {
      console.error("포인트 동기화 실패:", error);
      points.value = Number(localStorage.getItem('points') || 0);
    }
  } else {
    points.value = 0;
  }
};

const logout = () => {
  localStorage.removeItem('access_token');
  localStorage.removeItem('nickname');
  localStorage.removeItem('points'); // ⭐️ 로그아웃 시 포인트도 비워주기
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