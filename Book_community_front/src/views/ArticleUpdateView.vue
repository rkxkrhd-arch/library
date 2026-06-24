<template>
  <div>
    <h1>게시글 수정</h1>
    <form @submit.prevent="updateArticle" v-if="article">
      <div>
        <label>제목:</label>
        <input type="text" v-model="title" required />
      </div>
      
      <div>
        <label>내용:</label>
        <textarea v-model="content" rows="5" required></textarea>
      </div>

      <div>
        <label>이미지 첨부 (새 이미지를 올리면 기존 이미지가 변경됩니다):</label>
        <input type="file" @change="onFileChange" accept="image/*" />
      </div>

      <button type="submit">수정 완료</button>
      <button type="button" @click="$router.push({ name: 'ArticleDetail', params: { id: articleId } })">취소</button>
    </form>
    <div v-else>
      로딩 중...
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'

const route = useRoute()
const router = useRouter()
const articleId = route.params.id

const article = ref(null)
const title = ref('')
const content = ref('')
const imageFile = ref(null)

// 기존 게시글 데이터를 불러와서 입력창에 채워넣기
onMounted(async () => {
  try {
    const response = await api.get(`/articles/${articleId}/`)
    article.value = response.data
    title.value = article.value.title
    content.value = article.value.content
  } catch (error) {
    console.error('게시글 불러오기 실패:', error)
    alert('게시글을 불러올 수 없습니다.')
    router.push({ name: 'ArticleList' })
  }
})

const onFileChange = (event) => {
  imageFile.value = event.target.files[0]
}

const updateArticle = async () => {
  const formData = new FormData()
  formData.append('title', title.value)
  formData.append('content', content.value)
  
  // 새로운 이미지를 선택했을 때만 폼 데이터에 추가
  if (imageFile.value) {
    formData.append('image', imageFile.value)
  }

  try {
    // 수정을 의미하는 PUT 요청 사용
    await api.put(`/articles/${articleId}/`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    alert('게시글이 성공적으로 수정되었습니다.')
    router.push({ name: 'ArticleDetail', params: { id: articleId } })
  } catch (error) {
    console.error('게시글 수정 실패:', error)
    alert('수정 권한이 없거나 오류가 발생했습니다.')
  }
}
</script>