<template>
  <div v-if="article">
    <div class="article-detail">
      <h1>{{ article.title }}</h1>
      
      <div class="meta-info">
        <div class="author-container">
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
        </div>
        <span class="divider">|</span>
        <span>조회수: {{ article.views }}</span>
        <span class="divider">|</span>
        <span>작성일: {{ new Date(article.created_at).toLocaleString() }}</span>
      </div>
      
      <div v-if="isAuthor(article.author)" class="action-buttons">
        <button @click="goToUpdateArticle">글 수정</button>
        <button @click="deleteArticle" style="color: red;">글 삭제</button>
      </div>

      <hr />
      
      <div v-if="article.image">
        <img :src="`http://localhost:8000${article.image}`" alt="article image" style="max-width: 100%;" />
      </div>
      
      <p class="content">{{ article.content }}</p>

      <button 
        @click="toggleArticleLike" 
        :disabled="isArticleLiked" 
        :class="{ liked: isArticleLiked }"
      >
        {{ isArticleLiked ? '❤️ 추천 완료' : '🤍 추천하기' }} ({{ article.likes_count }})
      </button>
    </div>

    <hr />

    <div class="comment-section">
      <h3>댓글 ({{ article.comment_count }})</h3>
      
      <form @submit.prevent="submitComment">
        <input type="text" v-model="newComment" placeholder="댓글을 입력하세요..." required />
        <button type="submit">등록</button>
      </form>

      <div v-for="comment in article.comments" :key="comment.id" class="comment-item">
        
        <div v-if="editingCommentId === comment.id">
          <input type="text" v-model="editCommentContent" required />
          <button @click="updateComment(comment.id)">저장</button>
          <button @click="cancelEditComment">취소</button>
        </div>

        <div v-else>
          <div class="comment-author-box">
            <img 
              v-if="comment.author_badge" 
              :src="getImageUrl(comment.author_badge)" 
              alt="badge" 
              class="author-badge"
            />
            <strong :style="getAuthorStyle(comment.author_color)" class="comment-author-name">
              {{ comment.author_name }}
            </strong>
            <span class="comment-content-text">: {{ comment.content }}</span>
          </div>
          
          <div class="comment-actions">
            <button 
              @click="toggleCommentLike(comment)"
              :disabled="comment.like_users.includes(currentUserId)"
              :class="{ liked: comment.like_users.includes(currentUserId) }"
            >
              {{ comment.like_users.includes(currentUserId) ? '❤️' : '🤍' }} {{ comment.like_users.length }}
            </button>
            
            <span v-if="isAuthor(comment.author)">
              <button @click="startEditComment(comment)">수정</button>
              <button @click="deleteComment(comment.id)" style="color: red;">삭제</button>
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
  
  <div v-else>로딩 중...</div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'

const route = useRoute()
const router = useRouter()
const articleId = route.params.id

const article = ref(null)
const newComment = ref('')
const editingCommentId = ref(null)
const editCommentContent = ref('')
const currentUserId = Number(localStorage.getItem('userId'))

// 이미지 및 스타일 유틸
const images = import.meta.glob('@/assets/*.{png,jpg,jpeg}', { eager: true })
const getImageUrl = (itemName) => {
  let fileName = "default.png"
  if (itemName === "속독의 정파") fileName = "Badge1.png"
  else if (itemName === "SF장르 섭렵") fileName = "Badge2.png"
  else if (itemName === "닉네임 색상: 레드") fileName = "red_color.png"
  const path = `/src/assets/${fileName}`
  return images[path] ? images[path].default : ''
}

const getAuthorStyle = (authorColor) => {
  return authorColor === "닉네임 색상: 레드" ? { color: 'red', fontWeight: 'bold' } : { color: '#333333' }
}

const isAuthor = (authorId) => currentUserId === authorId

// 공통 토큰 가져오기 (헤더용)
const getAuthHeaders = () => {
  const token = localStorage.getItem('token') || localStorage.getItem('access')
  return { Authorization: `Bearer ${token}` } // Token 기반이라면 'Token ${token}'으로 변경
}

const fetchArticle = async () => {
  try {
    const response = await api.get(`/articles/${articleId}/`)
    article.value = response.data
  } catch (error) { console.error(error) }
}

const toggleArticleLike = async () => {
  if (isArticleLiked.value) return
  try {
    const response = await api.post(`/articles/${articleId}/likes/`, {}, { headers: getAuthHeaders() })
    article.value.likes_count = response.data.likes_count
    article.value.like_users.push(currentUserId)
  } catch (error) { alert('추천 실패') }
}

const submitComment = async () => {
  try {
    await api.post(`/articles/${articleId}/comments/`, { content: newComment.value }, { headers: getAuthHeaders() })
    newComment.value = ''
    fetchArticle()
  } catch (error) { alert('댓글 등록 실패') }
}

const toggleCommentLike = async (comment) => {
  if (comment.like_users.includes(currentUserId)) return
  try {
    await api.post(`/articles/${articleId}/comments/${comment.id}/likes/`, {}, { headers: getAuthHeaders() })
    comment.like_users.push(currentUserId)
  } catch (error) { alert('좋아요 실패') }
}

// 기타 수정/삭제 함수들 생략 (이전과 동일)
const isArticleLiked = computed(() => { return article.value?.like_users?.includes(currentUserId) ?? false })
const goToUpdateArticle = () => router.push({ name: 'ArticleUpdate', params: { id: articleId } })
const deleteArticle = async () => { if(confirm('삭제?')) { await api.delete(`/articles/${articleId}/`, { headers: getAuthHeaders() }); router.push({ name: 'ArticleList' }) } }
const startEditComment = (comment) => { editingCommentId.value = comment.id; editCommentContent.value = comment.content }
const cancelEditComment = () => { editingCommentId.value = null; editCommentContent.value = '' }
const updateComment = async (id) => { await api.put(`/articles/${articleId}/comments/${id}/`, { content: editCommentContent.value }, { headers: getAuthHeaders() }); cancelEditComment(); fetchArticle() }
const deleteComment = async (id) => { await api.delete(`/articles/${articleId}/comments/${id}/`, { headers: getAuthHeaders() }); fetchArticle() }

onMounted(fetchArticle)
</script>

<style scoped>
/* 이전과 동일한 스타일 유지 */
.meta-info { display: flex; align-items: center; gap: 10px; font-size: 14px; margin-bottom: 10px; }
.author-badge { width: 20px; height: 20px; }
.comment-author-box { display: flex; align-items: center; gap: 5px; }
.liked { color: red; font-weight: bold; }
button:disabled { cursor: not-allowed; opacity: 0.7; }
</style>