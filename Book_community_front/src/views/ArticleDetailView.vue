<template>
  <div v-if="article" class="container py-4" style="max-width: 820px;">
    <button class="btn btn-link text-muted px-0 mb-2 text-decoration-none" @click="$router.push({ name: 'ArticleList' })">
      <i class="bi bi-arrow-left"></i> 목록으로
    </button>

    <div class="card p-4 mb-4">
      <h2 class="fw-bold mb-3">{{ article.title }}</h2>

      <div class="d-flex align-items-center flex-wrap gap-2 pb-3 mb-3 border-bottom">
        <img
          v-if="article.author_badge"
          :src="getImageUrl(article.author_badge)"
          alt="badge"
          class="author-badge"
        />
        <span :style="getAuthorStyle(article.author_color)" class="fw-semibold">
          {{ article.author_name }}
        </span>
        <span class="text-muted small ms-2"><i class="bi bi-eye"></i> {{ article.views }}</span>
        <span class="text-muted small">· {{ new Date(article.created_at).toLocaleString() }}</span>

        <span v-if="isAuthor(article.author)" class="ms-auto d-flex gap-2">
          <button class="btn btn-sm btn-outline-primary" @click="goToUpdateArticle">수정</button>
          <button class="btn btn-sm btn-outline-danger" @click="deleteArticle">삭제</button>
        </span>
      </div>

      <div v-if="article.image" class="mb-3">
        <img :src="`http://localhost:8000${article.image}`" alt="article image" class="img-fluid rounded" />
      </div>

      <p class="content mb-4">{{ article.content }}</p>

      <div v-if="article.linked_book" class="card border-0 mb-4" style="background-color: #f8f9fa; border-radius: 12px;">
        <div class="card-body d-flex align-items-center gap-4 p-4">
          <img v-if="article.linked_book.cover_image" :src="article.linked_book.cover_image" alt="book cover" 
               style="width: 80px; height: 120px; object-fit: cover; border-radius: 6px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);" />
          <div class="flex-grow-1">
            <span class="badge mb-2" style="background-color: var(--brand-gold, #c5a880); color: white;">📖 이 글과 함께한 책</span>
            <h5 class="fw-bold mb-1">{{ article.linked_book.title }}</h5>
            <p class="text-muted small mb-0">{{ article.linked_book.author }}</p>
            <div class="mt-2">
              <button class="btn btn-sm btn-outline-secondary rounded-pill px-3" 
                      @click="$router.push(`/books/${article.linked_book.id}`)">
                책 자세히 보기
              </button>
            </div>
          </div>
        </div>
      </div>

      <div class="text-center">
        <button
          class="btn"
          :class="isArticleLiked ? 'btn-gold' : 'btn-outline-primary'"
          @click="toggleArticleLike"
          :disabled="isArticleLiked"
        >
          {{ isArticleLiked ? '❤️ 추천 완료' : '🤍 추천하기' }} · {{ article.likes_count }}
        </button>
      </div>
    </div>

    <div class="card p-4">
      <h5 class="fw-bold mb-3">💬 댓글 {{ article.comment_count }}</h5>

      <form @submit.prevent="submitComment" class="d-flex gap-2 mb-4">
        <input type="text" class="form-control" v-model="newComment" placeholder="댓글을 입력하세요..." required />
        <button type="submit" class="btn btn-primary px-4">등록</button>
      </form>

      <div v-if="!article.comments || article.comments.length === 0" class="text-muted text-center py-3">
        첫 댓글을 남겨보세요!
      </div>

      <div
        v-for="comment in article.comments"
        :key="comment.id"
        class="comment-item py-3 border-bottom"
      >
        <div v-if="editingCommentId === comment.id" class="d-flex gap-2">
          <input type="text" class="form-control" v-model="editCommentContent" required />
          <button class="btn btn-sm btn-primary" @click="updateComment(comment.id)">저장</button>
          <button class="btn btn-sm btn-outline-secondary" @click="cancelEditComment">취소</button>
        </div>

        <div v-else class="d-flex justify-content-between align-items-start gap-2">
          <div>
            <div class="d-flex align-items-center gap-2 mb-1">
              <img
                v-if="comment.author_badge"
                :src="getImageUrl(comment.author_badge)"
                alt="badge"
                class="author-badge"
              />
              <strong :style="getAuthorStyle(comment.author_color)">
                {{ comment.author_name }}
              </strong>
            </div>
            <span class="comment-content-text">{{ comment.content }}</span>
          </div>

          <div class="d-flex align-items-center gap-2 flex-shrink-0">
            <button
              class="btn btn-sm btn-light"
              @click="toggleCommentLike(comment)"
              :disabled="comment.like_users.includes(currentUserId)"
            >
              {{ comment.like_users.includes(currentUserId) ? '❤️' : '🤍' }} {{ comment.like_users.length }}
            </button>

            <template v-if="isAuthor(comment.author)">
              <button class="btn btn-sm btn-outline-primary" @click="startEditComment(comment)">수정</button>
              <button class="btn btn-sm btn-outline-danger" @click="deleteComment(comment.id)">삭제</button>
            </template>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div v-else class="text-center py-5">
    <div class="spinner-border text-primary" role="status"><span class="visually-hidden">Loading...</span></div>
  </div>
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
  const colorName = colorMap[authorColor] || '#333333'
  return { color: colorName, fontWeight: 'bold' }
}

const isAuthor = (authorId) => currentUserId === authorId

const fetchArticle = async () => {
  try {
    const response = await api.get(`/api/v1/articles/${articleId}/`)
    article.value = response.data
  } catch (error) { console.error(error) }
}

const toggleArticleLike = async () => {
  if (isArticleLiked.value) return
  try {
    const response = await api.post(`/api/v1/articles/${articleId}/likes/`)
    article.value.likes_count = response.data.likes_count
    article.value.like_users.push(currentUserId)
  } catch (error) { alert('추천 실패') }
}

const submitComment = async () => {
  try {
    await api.post(`/api/v1/articles/${articleId}/comments/`, { content: newComment.value })
    newComment.value = ''
    fetchArticle()
  } catch (error) { alert('댓글 등록 실패') }
}

const toggleCommentLike = async (comment) => {
  if (comment.like_users.includes(currentUserId)) return
  try {
    await api.post(`/api/v1/articles/${articleId}/comments/${comment.id}/likes/`)
    comment.like_users.push(currentUserId)
  } catch (error) { alert('좋아요 실패') }
}

const isArticleLiked = computed(() => { return article.value?.like_users?.includes(currentUserId) ?? false })
const goToUpdateArticle = () => router.push({ name: 'ArticleUpdate', params: { id: articleId } })

const deleteArticle = async () => { 
  if(confirm('삭제하시겠습니까?')) { 
    await api.delete(`/api/v1/articles/${articleId}/`); 
    router.push({ name: 'ArticleList' }) 
  } 
}

const startEditComment = (comment) => { editingCommentId.value = comment.id; editCommentContent.value = comment.content }
const cancelEditComment = () => { editingCommentId.value = null; editCommentContent.value = '' }

const updateComment = async (id) => { 
  await api.put(`/api/v1/articles/${articleId}/comments/${id}/`, { content: editCommentContent.value }); 
  cancelEditComment(); 
  fetchArticle() 
}

const deleteComment = async (id) => { 
  await api.delete(`/api/v1/articles/${articleId}/comments/${id}/`); 
  fetchArticle() 
}

onMounted(fetchArticle)
</script>

<style scoped>
.author-badge { width: 20px; height: 20px; object-fit: contain; }
.content { white-space: pre-wrap; line-height: 1.8; color: var(--color-text); }
.comment-item:last-child { border-bottom: none !important; }
button:disabled { cursor: not-allowed; opacity: 0.7; }
</style>