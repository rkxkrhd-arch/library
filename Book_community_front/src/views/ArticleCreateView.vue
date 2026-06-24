<template>
  <div>
    <h1>새 게시글 작성</h1>
    <form @submit.prevent="submitArticle">
      <div>
        <label>제목:</label>
        <input type="text" v-model="title" required />
      </div>
      
      <div>
        <label>내용:</label>
        <textarea v-model="content" rows="5" required></textarea>
      </div>

      <div>
        <label>이미지 첨부:</label>
        <input type="file" @change="onFileChange" accept="image/*" />
      </div>

      <button type="submit">작성 완료</button>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'

const router = useRouter()
const title = ref('')
const content = ref('')
const imageFile = ref(null)

const onFileChange = (event) => {
  // 선택된 파일을 변수에 저장
  imageFile.value = event.target.files[0]
}

const submitArticle = async () => {
  // 1. 이미지가 포함된 데이터를 보낼 때는 반드시 FormData를 사용해야 합니다.
  const formData = new FormData()
  formData.append('title', title.value)
  formData.append('content', content.value)
  
  if (imageFile.value) {
    formData.append('image', imageFile.value)
  }

  try {
    // 2. Content-Type을 multipart/form-data로 지정 (Axios가 보통 자동 처리하지만 명시하는 것이 안전)
    const response = await api.post('/articles/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    alert('게시글이 성공적으로 작성되었습니다.')
    router.push({ name: 'ArticleDetail', params: { id: response.data.id } })
  } catch (error) {
    console.error('게시글 작성 실패:', error)
    alert('작성 중 오류가 발생했습니다.')
  }
}
</script>