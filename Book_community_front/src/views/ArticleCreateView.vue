<template>
  <div class="container py-4" style="max-width: 720px;">
    <h2 class="fw-bold mb-4">✏️ 새 게시글 작성</h2>

    <div class="card p-4">
      <form @submit.prevent="submitArticle">
        <div class="mb-3">
          <label class="form-label">제목</label>
          <input type="text" class="form-control form-control-lg" v-model="title" placeholder="제목을 입력하세요" required />
        </div>

        <div class="mb-3">
          <label class="form-label">내용</label>
          <textarea class="form-control" v-model="content" rows="8" placeholder="내용을 입력하세요" required></textarea>
        </div>

        <div class="mb-4">
          <label class="form-label">이미지 첨부 <span class="text-muted small">(선택)</span></label>
          <input type="file" class="form-control" @change="onFileChange" accept="image/*" />
        </div>

        <div class="mb-4">
          <label class="form-label">📚 함께 리뷰할 책 선택 <span class="text-muted small">(선택)</span></label>
          
          <div class="input-group mb-2">
            <input type="text" class="form-control" v-model="searchKeyword" placeholder="책 제목이나 저자를 검색해보세요" @keyup.enter="searchBooks" />
            <button class="btn btn-outline-secondary" type="button" @click="searchBooks">검색</button>
          </div>

          <ul v-if="searchResults.length > 0" class="list-group mb-3 shadow-sm" style="max-height: 200px; overflow-y: auto;">
            <li v-for="book in searchResults" :key="book.id" 
                class="list-group-item list-group-item-action d-flex align-items-center gap-3"
                style="cursor: pointer;" @click="selectBook(book)">
              <img v-if="book.cover_image" :src="book.cover_image" style="width: 40px; height: 60px; object-fit: cover; border-radius: 4px;">
              <div v-else style="width: 40px; height: 60px; background: #eee; border-radius: 4px; display: flex; align-items:center; justify-content:center; font-size: 0.8rem;">No Img</div>
              <div>
                <div class="fw-bold">{{ book.title }}</div>
                <div class="small text-muted">{{ book.author }}</div>
              </div>
            </li>
          </ul>

          <div v-if="selectedBook" class="card bg-light border-0 p-3 d-flex flex-row align-items-center gap-3 mt-2">
            <img v-if="selectedBook.cover_image" :src="selectedBook.cover_image" style="width: 60px; height: 90px; object-fit: cover; border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <div class="flex-grow-1">
              <span class="badge bg-primary mb-1">선택된 도서</span>
              <h6 class="fw-bold mb-1">{{ selectedBook.title }}</h6>
              <p class="mb-0 small text-muted">{{ selectedBook.author }}</p>
            </div>
            <button type="button" class="btn btn-sm btn-outline-danger" @click="cancelBookSelection">선택 취소</button>
          </div>
        </div>

        <div class="d-flex justify-content-end gap-2">
          <button type="button" class="btn btn-outline-primary" @click="$router.back()">취소</button>
          <button type="submit" class="btn btn-primary px-4">작성 완료</button>
        </div>
      </form>
    </div>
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

const searchKeyword = ref('')
const searchResults = ref([])
const selectedBook = ref(null)

const onFileChange = (event) => {
  imageFile.value = event.target.files[0]
}

const searchBooks = async () => {
  if (!searchKeyword.value.trim()) return
  try {
    const response = await api.get(`/api/v1/books/?search=${searchKeyword.value}`)
    searchResults.value = response.data
  } catch (error) {
    console.error('책 검색 실패:', error)
  }
}

const selectBook = (book) => {
  selectedBook.value = book
  searchResults.value = []
  searchKeyword.value = ''
}

const cancelBookSelection = () => {
  selectedBook.value = null
}

const submitArticle = async () => {
  const formData = new FormData()
  formData.append('title', title.value)
  formData.append('content', content.value)
  
  if (imageFile.value) {
    formData.append('image', imageFile.value)
  }

  if (selectedBook.value) {
    formData.append('linked_book_id', selectedBook.value.id)
  }

  try {
    const response = await api.post('/api/v1/articles/', formData)
    alert('게시글이 성공적으로 작성되었습니다.')
    router.push({ name: 'ArticleDetail', params: { id: response.data.id } })
  } catch (error) {
    console.error('게시글 작성 실패:', error)
    if (error.response && error.response.data) {
      console.log('❌ 백엔드가 알려준 에러 원인:', error.response.data)
    }
    alert('작성 중 오류가 발생했습니다.')
  }
}
</script>