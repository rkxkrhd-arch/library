<template>
  <div class="container py-5" v-if="book">
    <div class="mb-4">
      <button class="btn btn-link text-muted px-0 text-decoration-none" @click="$router.back()">
        <i class="bi bi-arrow-left"></i> 목록으로 돌아가기
      </button>
    </div>

    <div class="row">
      <div class="col-md-4">
        <img 
          :src="book.cover_image || 'https://via.placeholder.com/300x400?text=No+Image'" 
          class="img-fluid rounded shadow" 
          alt="도서 커버"
        >
      </div>
      
      <div class="col-md-8">
        <span class="badge bg-primary mb-2">{{ book.category_name }}</span>
        <h1 class="fw-bold mb-3">{{ book.title }}</h1>
        <p class="text-muted fs-5 mb-4">
          ✍️ {{ book.author }} | 🏢 {{ book.publisher }}
        </p>
        <hr>
        <h5 class="fw-bold mb-3">책 소개</h5>
        <p class="text-secondary" style="line-height: 1.8;">
          {{ book.description || '제공된 소개글이 없습니다.' }}
        </p>
      </div>
    </div>
  </div>
  
  <div v-else class="container py-5 text-center">
    <div class="spinner-border text-primary" role="status">
      <span class="visually-hidden">Loading...</span>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
// import axios from 'axios';
import api from '@/api'

const route = useRoute();
const book = ref(null);

onMounted(async () => {
  try {
    //const res = await axios.get(`http://127.0.0.1:8000/api/v1/books/${route.params.id}/`);
    const res = await api.get(`/api/v1/books/${route.params.id}/`)
    book.value = res.data;
  } catch (err) {
    console.error('도서 상세 정보 로드 실패:', err);
    alert('도서 정보를 불러오는 중 오류가 발생했습니다.');
  }
});
</script>

<style scoped>
/* 상세 페이지 스타일 */
img {
  transition: transform 0.3s ease;
}
img:hover {
  transform: scale(1.02);
}
</style>