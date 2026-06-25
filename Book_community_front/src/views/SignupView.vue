<template>
  <div class="container mt-5" style="max-width: 500px;">
    <div class="text-center mb-4">
      <div class="display-5">📖</div>
      <h2 class="fw-bold mb-1">회원가입</h2>
      <p class="text-muted">AI Book 커뮤니티의 멤버가 되어보세요</p>
    </div>
    <div class="card p-4">
      <form @submit.prevent="signup">
        <div class="mb-3">
          <label class="form-label">아이디</label>
          <input type="text" class="form-control" v-model="form.username" placeholder="아이디를 입력하세요">
        </div>
        <div class="mb-3">
          <label class="form-label">비밀번호</label>
          <input type="password" class="form-control" v-model="form.password" placeholder="대문자, 특수문자 포함">
          <small v-if="form.password && !isPasswordValid" class="text-danger">
            비밀번호가 조건에 맞지 않습니다.
          </small>
          <small v-else-if="form.password && isPasswordValid" class="text-success">
            사용 가능한 비밀번호입니다.
          </small>
        </div>
        <div class="mb-3">
          <label class="form-label">비밀번호 확인</label>
          <input type="password" class="form-control" v-model="form.passwordConfirm" placeholder="비밀번호를 다시 입력하세요">
          
          <small v-if="form.passwordConfirm && isPasswordMatch" class="text-success">비밀번호가 일치합니다.</small>
          <small v-if="form.passwordConfirm && !isPasswordMatch" class="text-danger">비밀번호가 일치하지 않습니다.</small>
        </div>
        <div class="mb-3">
          <label class="form-label">닉네임</label>
          <input type="text" class="form-control" v-model="form.nickname" placeholder="닉네임을 입력하세요">
        </div>
        <button type="submit" class="btn btn-primary w-100 btn-lg">가입하기</button>
      </form>
    </div>
  </div>

  <div class="container mt-5" style="max-width: 500px;">
    <div class="modal fade" id="alertModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-body text-center py-4">
            <h4 class="text-danger mb-3">⚠️</h4>
            <p>{{ modalMessage }}</p>
            <button type="button" class="btn btn-primary w-100" data-bs-dismiss="modal">확인</button>
          </div>
        </div>
      </div>
    </div>
    
  </div>
</template>
<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';
import * as bootstrap from 'bootstrap';

const form = ref({ username: '', password: '', passwordConfirm: '', nickname: '' });
const modalMessage = ref('');
let alertModal = null;
const router = useRouter();

onMounted(() => {
  alertModal = new bootstrap.Modal(document.getElementById('alertModal'));
});

const isPasswordValid = computed(() => /^(?=.*[A-Z])(?=.*[!@#$%^&*]).{8,}$/.test(form.value.password));
const isPasswordMatch = computed(() => form.value.password === form.value.passwordConfirm);

const signup = async () => {
  if (!form.value.username || !form.value.password || !form.value.nickname || !form.value.passwordConfirm) {
    modalMessage.value = '모든 필수 사항을 입력해주세요.';
    alertModal.show();
    return;
  }
  if (!isPasswordValid.value) {
    modalMessage.value = '비밀번호 형식이 올바르지 않습니다.';
    alertModal.show();
    return;
  }
  if (!isPasswordMatch.value) {
    modalMessage.value = '비밀번호가 일치하지 않습니다.';
    alertModal.show();
    return;
  }

  // 백엔드 연동 로직
  try {
    await axios.post('http://127.0.0.1:8000/accounts/signup/', {
      username: form.value.username,
      nickname: form.value.nickname,
      password1: form.value.password, 
      password2: form.value.passwordConfirm,
    });

    alert(`${form.value.nickname}님, 가입을 환영합니다!`);
    router.push('/'); 
  } catch (error) {
    console.error('회원가입 에러 상세정보:', error.response);
    
    if (error.response && error.response.data && typeof error.response.data === 'object') {
      const errorData = error.response.data;
      let errorMsg = '';
      
      for (const key in errorData) {
        const messages = Array.isArray(errorData[key]) ? errorData[key].join(', ') : errorData[key];
        errorMsg += `[${key}] ${messages}\n`;
      }
      modalMessage.value = `회원가입 실패:\n${errorMsg}`;
    } else {
      modalMessage.value = '회원가입 실패:\n이미 존재하는 아이디/닉네임이거나 입력 형식이 올바르지 않습니다.';
    }
    alertModal.show();
  }
};
</script>