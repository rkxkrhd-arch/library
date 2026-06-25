<template>
  <div class="container py-4" style="max-width: 820px;">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h2 class="fw-bold mb-1">💬 커뮤니티</h2>
        <p class="text-muted mb-0">독서 경험과 생각을 자유롭게 나눠보세요.</p>
      </div>
      <button class="btn btn-primary" @click="$router.push({ name: 'ArticleCreate' })">
        <i class="bi bi-pencil-square me-1"></i> 글 작성
      </button>
    </div>

    <div v-if="articles.length === 0" class="card text-center text-muted py-5">
      <p class="fs-5 mb-0">📭 아직 게시글이 없어요. 첫 글을 작성해 보세요!</p>
    </div>

    <div v-else class="d-flex flex-column gap-3">
      <router-link
        v-for="article in articles"
        :key="article.id"
        :to="{ name: 'ArticleDetail', params: { id: article.id } }"
        class="card article-card p-3 text-decoration-none"
      >
        <h5 class="fw-bold mb-2 text-dark">{{ article.title }}</h5>

        <div class="d-flex align-items-center flex-wrap gap-2 mb-2">
          <img
            v-if="article.author_badge"
            :src="getImageUrl(article.author_badge)"
            alt="badge"
            class="author-badge"
          />
          <span :style="getAuthorStyle(article.author_color)" class="author-name fw-semibold">
            {{ article.author_name }}
          </span>
          <span class="text-muted small">· {{ formatDate(article.created_at) }}</span>
        </div>

        <div class="d-flex gap-3 small text-muted">
          <span><i class="bi bi-eye"></i> {{ article.views }}</span>
          <span><i class="bi bi-heart-fill text-danger"></i> {{ article.likes_count }}</span>
          <span><i class="bi bi-chat-dots"></i> {{ article.comment_count }}</span>
        </div>
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'

const articles = ref([])

// 💡 매핑 객체들을 마이페이지와 동일하게 선언
const itemImageMap = {
  "속독의 정파": "Badge1.png",
  "SF장르 섭렵": "Badge2.png",
  "북 콜렉터": "Badge3.png",
  "닉네임 색상: 레드": "NickColor1.png",
  "닉네임 색상: 블루": "NickColor2.png",
  "닉네임 색상: 골드": "NickColor3.png",
};

const colorMap = {
  "닉네임 색상: 레드": "red",
  "닉네임 색상: 블루": "blue",
  "닉네임 색상: 골드": "gold"
};

const images = import.meta.glob('@/assets/*.{png,jpg,jpeg}', { eager: true })

const getImageUrl = (itemName) => {
  const fileName = itemImageMap[itemName] || "default.png"
  const path = `/src/assets/${fileName}`
  return images[path] ? images[path].default : ''
}

const getAuthorStyle = (authorColor) => {
  const colorName = colorMap[authorColor] || 'var(--color-text)'
  return { color: colorName, fontWeight: 'bold' }
}

onMounted(async () => {
  try {
    const response = await api.get('/api/v1/articles/')
    articles.value = response.data
  } catch (error) {
    console.error('게시글 목록을 불러오는데 실패했습니다.', error)
  }
})

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString()
}
</script>

<style scoped>
/* 기존 스타일 그대로 사용 */
.article-card { transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease; }
.article-card:hover { border-color: var(--color-primary); }
.author-badge { width: 20px; height: 20px; object-fit: contain; }
</style>