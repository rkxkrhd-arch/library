<template>
  <div class="container py-4" style="max-width: 720px;">
    <h2 class="fw-bold mb-4">📝 게시글 수정</h2>

    <div class="card p-4" v-if="article">
      <form @submit.prevent="updateArticle">
        <div class="mb-3">
          <label class="form-label">제목</label>
          <input type="text" class="form-control form-control-lg" v-model="title" required />
        </div>

        <div class="mb-3">
          <label class="form-label">내용</label>
          <textarea class="form-control" v-model="content" rows="8" required></textarea>
        </div>

        <div class="mb-4">
          <label class="form-label">이미지 첨부 <span class="text-muted small">(새 이미지를 올리면 기존 이미지가 변경됩니다)</span></label>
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
          <button type="button" class="btn btn-outline-primary" @click="$router.push({ name: 'ArticleDetail', params: { id: articleId } })">취소</button>
          <button type="submit" class="btn btn-primary px-4">수정 완료</button>
        </div>
      </form>
    </div>

    <div v-else class="text-center py-5">
      <div class="spinner-border text-primary" role="status"><span class="visually-hidden">Loading...</span></div>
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

// 도서 검색 관련 변수
const searchKeyword = ref('')
const searchResults = ref([])
const selectedBook = ref(null)

// ⭐️ 기존 게시글 데이터를 불러와서 입력창에 채워넣기
onMounted(async () => {
  try {
    const response = await api.get(`/api/v1/articles/${articleId}/`)
    article.value = response.data
    title.value = article.value.title
    content.value = article.value.content
    
    // 💡 핵심: 기존 글에 이미 연결된 책이 있다면, 수정 화면에도 그 책을 미리 띄워줍니다!
    if (article.value.linked_book) {
      selectedBook.value = article.value.linked_book
    }
    
  } catch (error) {
    console.error('게시글 불러오기 실패:', error)
    alert('게시글을 불러올 수 없습니다.')
    router.push({ name: 'ArticleList' })
  }
})

const onFileChange = (event) => {
  imageFile.value = event.target.files[0]
}

// ⭐️ 책 검색 함수
const searchBooks = async () => {
  if (!searchKeyword.value.trim()) return
  try {
    const response = await api.get(`/api/v1/books/?search=${searchKeyword.value}`)
    searchResults.value = response.data
  } catch (error) {
    console.error('책 검색 실패:', error)
  }
}

// ⭐️ 책 선택 및 취소 함수
const selectBook = (book) => {
  selectedBook.value = book
  searchResults.value = []
  searchKeyword.value = ''
}

const cancelBookSelection = () => {
  selectedBook.value = null
}

const updateArticle = async () => {
  const formData = new FormData()
  formData.append('title', title.value)
  formData.append('content', content.value)
  
  if (imageFile.value) {
    formData.append('image', imageFile.value)
  }

  // ⭐️ 핵심 로직: 수정을 누를 때 책 정보 업데이트 처리
  if (selectedBook.value) {
    // 책이 선택되어 있으면 해당 책 ID 전송
    formData.append('linked_book_id', selectedBook.value.id)
  } else {
    // 사용자가 '선택 취소'를 눌러 책을 지웠다면 빈 값을 보내 백엔드에서도 지우도록 함
    formData.append('linked_book_id', '')
  }

  try {
    await api.put(`/api/v1/articles/${articleId}/`, formData)

    alert('게시글이 성공적으로 수정되었습니다.')
    router.push({ name: 'ArticleDetail', params: { id: articleId } })
  } catch (error) {
    console.error('게시글 수정 실패:', error)
    
    if (error.response && error.response.data) {
      console.log('❌ 백엔드가 알려준 에러 원인:', error.response.data)
    }
    
    alert('수정 권한이 없거나 오류가 발생했습니다.')
  }
}
</script>