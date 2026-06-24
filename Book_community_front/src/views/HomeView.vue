<template>
  <div class="container mt-4">
    
    <div class="banner-area text-center mb-4">
      <img src="@/assets/banner.png" alt="메인 배너" class="img-fluid rounded-4 shadow">
      <div class="banner-text position-absolute top-50 start-50 translate-middle text-white">
        <h1 class="display-3 fw-bold">AI와 함께하는 도서관</h1>
        <p class="lead">나만의 스마트한 독서 경험을 시작하세요</p>
      </div>
    </div>

    <div class="d-flex justify-content-center gap-4 mb-5">
      <router-link 
        v-for="menu in menus" 
        :key="menu.name" 
        :to="getRoute(menu.name)" 
        class="text-center" 
        style="text-decoration: none; color: inherit;"
      >
        <div class="icon-circle bg-light shadow-sm p-3 mb-2 rounded-circle">
          {{ menu.icon }}
        </div>
        <small class="mt-2 d-block">{{ menu.name }}</small>
      </router-link>
    </div>

    <div class="container" style="max-width: 800px;">
      <h3 class="mb-3">오늘의 추천 도서 📚</h3>
      
      <div v-if="isLoading" class="text-center my-5">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
      </div>

      <div v-else class="row row-cols-1 row-cols-md-2 g-4 mb-5">
        <div v-for="book in recommendedBooks" :key="book.id" class="col">
          <div class="card h-100 shadow-sm p-3">
            <div class="d-flex align-items-center">
              
              <img :src="book.cover_image" class="rounded me-3 border" style="width: 80px; height: 110px; object-fit: cover;" alt="도서 표지">
              
              <div>
                <h6 class="fw-bold mb-1" style="display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">
                  {{ book.title }}
                </h6>
                <p class="text-muted mb-1" style="font-size: 0.85rem;">{{ book.author }}</p>
                <span class="badge bg-light text-dark border">
                  {{ book.category_name ? book.category_name.split('>')[1] || '일반' : '일반' }}
                </span>
              </div>

            </div>
          </div>
        </div>
      </div>
      
    </div>
  </div>
</template>


<script setup>
import { ref, onMounted } from 'vue';
// axios 대신 우리가 설정해둔 api 인스턴스를 불러옵니다.
import api from '@/api'; 

// --- (1) 메뉴 데이터 및 라우팅 설정 ---
const menus = [
  { name: '도서찾기', icon : '🔎'},
  { name: '이벤트', icon: '🎁' },
  { name: '커뮤니티', icon: '💬'},
  { name: '창작지원 AI', icon : '✒️'},
  { name: '상점', icon: '🏬'},
];

const getRoute = (name) => {
  if (name === '도서찾기') return '/books';
  if (name === '이벤트') return '/event';
  if (name === '커뮤니티') return { name: 'ArticleList' }; 
  if (name === '상점') return '/shop';
  if (name === '창작지원 AI') return '/chatbot';
  return '/';
};

// --- (2) 추천 도서 상태 관리 ---
const recommendedBooks = ref([]);
const isLoading = ref(true);

// --- (3) 백엔드 API 호출 로직 ---
const fetchRecommendations = async () => {
  try {
    // api 인스턴스가 토큰과 기본 URL을 알아서 처리해주므로 코드가 매우 짧아집니다!
    // 주의: 백엔드 URL이 'http://127.0.0.1:8000/api/v1/books/recommendations/' 라고 가정했습니다.
    // 만약 '/api/v1/' 이 안 붙는 경로라면 api.get 대신 기존대로 axios를 쓰시되 토큰 이름만 주의해 주세요.
    const response = await api.get('/books/recommendations/');
    
    recommendedBooks.value = response.data;
  } catch (error) {
    console.error('추천 도서를 불러오는데 실패했습니다:', error);
  } finally {
    isLoading.value = false;
  }
};

// --- (4) 라이프사이클 훅 ---
onMounted(() => {
  fetchRecommendations();
});
</script>


<style scoped>
/* 메인 배너 스타일 (기존 코드 유지) */
.banner-area { 
  position: relative; 
  width: 100%; 
  max-width: 800px; 
  margin: 0 auto; 
  height: 300px; 
  overflow: hidden; 
}
.banner-area img { 
  width: 100%; 
  height: 100%; 
  object-fit: cover; 
  filter: brightness(70%); 
}
.banner-text { 
  position: absolute; 
  top: 50%; 
  left: 50%; 
  transform: translate(-50%, -50%); 
  width: 100%; 
  text-align: center; 
  color: white; 
  text-shadow: 2px 2px 4px rgba(0,0,0,0.5); 
}

/* 메뉴 아이콘 스타일 추가 */
.icon-circle {
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  margin: 0 auto;
  transition: transform 0.2s ease-in-out;
}
.icon-circle:hover {
  transform: translateY(-5px);
  cursor: pointer;
}
</style>