<template>
  <div class="book-list">
    <div v-for="book in books" :key="book.id" class="book-card">
      <h3>{{ book.title }}</h3>
      <p>{{ book.author }}</p>
    </div>
  </div>
</template>

<script setup>
const books = [
  { id: 1, title: '데미안', author: '헤르만 헤세' },
  { id: 2, title: '코스모스', author: '칼 세이건' },
]
</script>