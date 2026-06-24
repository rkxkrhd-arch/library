<template>
  <div>
    <h1>자유 게시판</h1>
    <button @click="$router.push({ name: 'ArticleCreate' })">글 작성하기</button>

    <div class="article-list">
      <div v-for="article in articles" :key="article.id" class="article-card">
        <router-link :to="{ name: 'ArticleDetail', params: { id: article.id } }">
          <h3>{{ article.title }}</h3>
        </router-link>
        
        <p class="author-container">
          <span>작성자: </span>
          
          <img 
            v-if="article.author_badge" 
            :src="getImageUrl(article.author_badge)" 
            alt="badge" 
            class="author-badge"
          />
          
          <span :style="getAuthorStyle(article.author_color)" class="author-name">
            {{ article.author_name }}
          </span>
          
          <span class="text-muted"> | 🕒 {{ formatDate(article.created_at) }}</span>
        </p>
        
        <p>👁️ 조회수: {{ article.views }} | ❤️ 추천: {{ article.likes_count }} | 💬 댓글: {{ article.comment_count }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api' // 기존에 쓰시던 api 인스턴스 그대로 유지합니다.

const articles = ref([])

// 💡 마이페이지에서 성공하신 Vite 이미지 로더 방식을 그대로 사용합니다.
const images = import.meta.glob('@/assets/*.{png,jpg,jpeg}', { eager: true })
const getImageUrl = (itemName) => {
  let fileName = "default.png"
  if (itemName === "속독의 정파") fileName = "Badge1.png"
  else if (itemName === "SF장르 섭렵") fileName = "Badge2.png"
  else if (itemName === "닉네임 색상: 레드") fileName = "red_color.png"
  
  const path = `/src/assets/${fileName}`
  return images[path] ? images[path].default : ''
}

// 💡 작성자의 색상 아이템 장착 정보에 따라 글자 색상을 판단하는 함수
const getAuthorStyle = (authorColor) => {
  if (authorColor === "닉네임 색상: 레드") {
    return { color: 'red', fontWeight: 'bold' }
  }
  return { color: '#333333' } // 기본 작성자 글자 색상
}

onMounted(async () => {
  try {
    const response = await api.get('/articles/')
    articles.value = response.data
  } catch (error) {
    console.error('게시글 목록을 불러오는데 실패했습니다.', error)
  }
})

// 날짜 포맷팅 함수
const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString()
}
</script>

<style scoped>
.article-card {
  border: 1px solid #ddd;
  padding: 15px;
  margin-bottom: 10px;
  border-radius: 8px;
}

/* 💡 정렬이 삐뚤어지지 않도록 한 줄로 예쁘게 모아주는 정렬 스타일 추가 */
.author-container {
  display: flex;
  align-items: center;
  gap: 5px; /* 요소들 사이의 좁은 간격 */
  margin-bottom: 8px;
}

.author-badge {
  width: 20px;
  height: 20px;
  object-fit: contain;
  display: inline-block;
}

.author-name {
  display: inline-block;
}

.text-muted {
  color: #6c757d;
}
</style>