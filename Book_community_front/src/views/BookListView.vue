<template>
  <div class="container py-4">
    <div class="row mb-4">
      <div class="col-12">
        <div class="input-group input-group-lg shadow-sm">
          <span class="input-group-text bg-white border-end-0">🔍</span>
          <input 
            v-model="searchQuery" 
            type="text" 
            class="form-control border-start-0 ps-0" 
            placeholder="책 이름 또는 작가를 입력하여 검색하세요..."
            @input="handleSearch"
          />
        </div>
      </div>
    </div>

    <div class="row">
      <div class="col-md-3 mb-4">
        <div class="card shadow-sm border-0 sticky-top" style="top: 20px;">
          <div class="card-header cat-header text-white fw-bold">
            📁 카테고리 분류
          </div>
          <div class="list-group list-group-flush">
            <button 
              class="list-group-item list-group-item-action d-flex align-items-center gap-2 py-3"
              :class="{ active: selectedCategory === '' }"
              @click="selectCategory('')"
            >
              <span>🌐</span> 전체 도서 보기
            </button>
            
            <button 
              v-for="cat in categories" 
              :key="cat.id"
              class="list-group-item list-group-item-action d-flex align-items-center gap-2 py-3"
              :class="{ active: selectedCategory === cat.id }"
              @click="selectCategory(cat.id)"
            >
              <span>📚</span> {{ cat.name.includes('>') ? cat.name.split('>')[1] : cat.name }}
            </button>
          </div>
        </div>
      </div>

      <div class="col-md-9">
        <div v-if="books.length === 0" class="text-center py-5 text-muted card shadow-sm border-0">
          <p class="fs-4 mb-0">😢 조건에 맞는 도서가 없습니다.</p>
        </div>

        <div v-else class="row row-cols-1 row-cols-md-3 g-4">
          <div v-for="book in books" :key="book.id" class="col">
            <div class="card h-100 shadow-sm border-0 hvr-float">
              <img 
                :src="book.cover_image || 'https://via.placeholder.com/150x200?text=No+Image'" 
                class="card-img-top object-fit-cover" 
                alt="도서 커버"
                style="height: 220px;"
              />
              <div class="card-body">
                <span class="badge cat-badge mb-2">{{ book.category_name }}</span>
                <h5 class="card-title text-truncate fw-bold mb-1" :title="book.title">
                  {{ book.title }}
                </h5>
                <p class="card-text text-muted small mb-1">✍️ {{ book.author }} | 🏢 {{ book.publisher }}</p>
                <p class="card-text text-truncate-2 small text-secondary">
                  {{ book.description }}
                </p>
              </div>
              <div class="card-footer bg-white border-top-0 pb-3">
               <button class="btn btn-outline-primary btn-sm w-100" @click="$router.push({ name: 'book-detail', params: { id: book.id } })">상세보기</button>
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
import axios from 'axios';

const books = ref([]);
const categories = ref([]);
const searchQuery = ref('');
const selectedCategory = ref('');
let debounceTimer = null; // 검색 최적화용 타이머

// 1. 도서 데이터 가져오기 (검색 + 카테고리 필터)
const fetchBooks = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:8000/api/v1/books/', {
      params: {
        search: searchQuery.value,
        category: selectedCategory.value
      }
    });
    books.value = res.data;
  } catch (err) {
    console.error('도서 목록 로드 실패:', err);
  }
};

// 2. 검색 핸들러 (디바운스 적용)
const handleSearch = () => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    fetchBooks();
  }, 300); // 300ms 대기
};

// 3. 카테고리 목록 API 호출
const fetchCategories = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:8000/api/v1/books/categories/');
    categories.value = res.data;
  } catch (err) {
    console.error('카테고리 로드 실패:', err);
  }
};

// 4. 카테고리 선택 시 처리
const selectCategory = (catId) => {
  selectedCategory.value = catId;
  fetchBooks(); 
};

onMounted(() => {
  fetchBooks();
  fetchCategories();
});
</script>

<style scoped>
.hvr-float { transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out; }
.hvr-float:hover { transform: translateY(-5px); box-shadow: 0 .5rem 1rem rgba(46,42,38,.12)!important; }
.text-truncate-2 { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }

.cat-header { background: var(--color-primary); }
.cat-badge { background: var(--brand-teal-soft); color: var(--brand-teal-dark); }

/* 카테고리 선택 항목 강조색을 테마에 맞춤 */
.list-group-item-action.active {
  background: var(--color-primary);
  border-color: var(--color-primary);
}
.list-group-item-action:hover {
  background: var(--color-surface-alt);
}
</style>