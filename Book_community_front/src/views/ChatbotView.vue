<template>
  <div class="container mt-5" style="max-width: 800px;">
    <h2 class="mb-4 text-center">🤖 창작 지원 AI 조수</h2>
    <p class="text-center text-muted mb-4">
      아이디어 발상, 플롯 구성, 문장 교정 및 스타일 개선 등 창작 전반에 걸친 도움을 드립니다.
    </p>

    <div class="d-flex justify-content-center gap-2 mb-4">
      <button class="btn btn-outline-primary" :class="{ active: currentMode === 'idea' }" @click="setMode('idea', '아이디어 발상')">💡 아이디어</button>
      <button class="btn btn-outline-success" :class="{ active: currentMode === 'plot' }" @click="setMode('plot', '플롯 구성')">🗺️ 플롯 구성</button>
      <button class="btn btn-outline-warning" :class="{ active: currentMode === 'grammar' }" @click="setMode('grammar', '문장 교정')">✍️ 문장 교정</button>
      <button class="btn btn-outline-info" :class="{ active: currentMode === 'style' }" @click="setMode('style', '스타일 개선')">✨ 스타일 개선</button>
    </div>

    <div class="card shadow-sm mb-3 bg-light">
      <div class="card-body chat-box" style="height: 450px; overflow-y: auto;">
        <div v-for="(msg, index) in chatHistory" :key="index" class="mb-3" :class="{'text-end': msg.isUser}">
          <div class="d-inline-block p-3 rounded-4 shadow-sm" 
               :class="msg.isUser ? 'bg-primary text-white' : 'bg-white text-dark'" 
               style="max-width: 80%; text-align: left; line-height: 1.6;">
            <span v-if="!msg.isUser" class="fw-bold d-block mb-1 text-primary">AI 조수</span>
            {{ msg.text }}
          </div>
        </div>
      </div>
    </div>

    <form @submit.prevent="sendMessage" class="d-flex gap-2">
      <input type="text" class="form-control form-control-lg" v-model="userInput" :placeholder="`${modeName}에 대해 무엇이든 물어보세요!`" :disabled="isLoading">
      <button type="submit" class="btn btn-primary px-4 fw-bold" :disabled="isLoading || !userInput.trim()">
        {{ isLoading ? '생성 중...' : '전송' }}
      </button>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import axios from 'axios';

const currentMode = ref('idea');
const modeName = ref('아이디어 발상');
const userInput = ref('');
const isLoading = ref(false);

const chatHistory = ref([
  { isUser: false, text: "안녕하세요! 어떤 창작 작업을 도와드릴까요? 위의 버튼을 눌러 모드를 선택해 주세요." }
]);

const setMode = (mode, name) => {
  currentMode.value = mode;
  modeName.value = name;
};

const sendMessage = async () => {
  if (!userInput.value.trim()) return;

  // 1. 내 메시지를 화면에 추가
  const myMessage = userInput.value;
  chatHistory.value.push({ isUser: true, text: myMessage });
  userInput.value = ''; // 입력창 비우기
  isLoading.value = true;

  try {
    const token = localStorage.getItem('access_token');
    const headers = token ? { Authorization: `Bearer ${token}` } : {};

    // 2. 백엔드로 메시지와 현재 모드(플롯, 교정 등)를 전송
    const response = await axios.post('http://127.0.0.1:8000/api/v1/books/chatbot/', {
      message: myMessage,
      mode: currentMode.value
    }, { headers });

    // 3. AI의 답변을 화면에 추가
    chatHistory.value.push({ isUser: false, text: response.data.reply });

  } catch (error) {
    console.error('AI 응답 실패:', error);
    chatHistory.value.push({ isUser: false, text: "앗, 통신에 문제가 발생했습니다. 다시 시도해 주세요." });
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
/* 스크롤바 예쁘게 꾸미기 */
.chat-box::-webkit-scrollbar { width: 8px; }
.chat-box::-webkit-scrollbar-thumb { background: #ccc; border-radius: 4px; }
</style>