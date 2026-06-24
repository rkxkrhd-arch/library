<template>
  <div class="container mt-5" style="max-width: 500px;">
    <h2 class="fw-bold mb-4">회원탈퇴</h2>
    
    <div class="card p-4 shadow-sm">
      <p class="text-danger mb-4">
        회원탈퇴를 진행하시겠습니까?<br>
        탈퇴 시 모든 정보는 복구할 수 없습니다.
      </p>

      <div class="form-check mb-4">
        <input 
          class="form-check-input" 
          type="checkbox" 
          id="confirmDelete" 
          v-model="isConfirmed"
        >
        <label class="form-check-label" for="confirmDelete">
          정말 탈퇴하시겠습니까?
        </label>
      </div>

      <button 
        class="btn w-100" 
        :class="isConfirmed ? 'btn-danger' : 'btn-secondary'" 
        :disabled="!isConfirmed"
        @click="deleteAccount"
      >
        탈퇴하기
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';

const router = useRouter();
const isConfirmed = ref(false); // 체크박스 상태

const deleteAccount = async () => {
  if (!isConfirmed.value) return;

  try {
    // 백엔드 탈퇴 API 호출 (백엔드 팀원이 API를 만든 후 경로 확인하세요)
    await axios.delete('http://localhost:8000/accounts/delete/', {
      headers: {
        Authorization: `Token ${localStorage.getItem('token')}`
      }
    });

    alert('탈퇴가 완료되었습니다.');
    
    // 로컬 데이터 삭제 및 초기화
    localStorage.removeItem('token');
    localStorage.removeItem('nickname');
    
    router.push('/');
    window.location.reload();
  } catch (error) {
    console.error("탈퇴 실패:", error);
    alert('탈퇴 처리에 실패했습니다.');
  }
};
</script>