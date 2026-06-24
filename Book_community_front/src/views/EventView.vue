<template>
  <div class="container mt-5 text-center">
    <h2 class="mb-5">출석체크 이벤트</h2>
    <p class="text-info fw-bold mb-3">포인트를 모아 커뮤니티에 사용할 수 있는 이모티콘을 획득하세요!</p>

    <div class="d-flex flex-column align-items-center">
      <div class="position-relative mb-2">
        <img src="@/assets/BookEvent.jpg" class="rounded shadow" style="width: 300px;">
      </div>

      <div class="stamp-overlay-horizontal mb-4">
        <div v-for="(day, index) in weekDays" :key="index" 
             class="stamp-box-horizontal" 
             :class="{'active': day.checked}">
          {{ day.name }}
        </div>
      </div>

      <div class="text-center">
        <button @click="checkAttendance" class="btn btn-primary btn-lg px-5 shadow mb-3">
          오늘의 출석 체크하기
        </button>
        <p class="fs-5">현재 포인트: <strong>{{ points }} pt</strong></p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import axios from 'axios';

const points = ref(0);
const weekDays = ref([
  { name: '월', checked: false }, { name: '화', checked: false },
  { name: '수', checked: false }, { name: '목', checked: false },
  { name: '금', checked: false }, { name: '토', checked: false },
  { name: '일', checked: false }
]);

// 출석 체크 API 호출 및 포인트 갱신
const checkAttendance = async () => {
  const todayIndex = new Date().getDay() === 0 ? 6 : new Date().getDay() - 1;
  
  if (todayIndex < 0 || todayIndex >= 7) return;

  if (!weekDays.value[todayIndex].checked) {
    try {
      // 모든 토큰 키를 'token'으로 통일
      const token = localStorage.getItem('token');
      
      const response = await axios.post('http://127.0.0.1:8000/accounts/attendance/', {}, {
        headers: { Authorization: `Bearer ${token}` }
      });

      weekDays.value[todayIndex].checked = true;
      localStorage.setItem('attendance', JSON.stringify(weekDays.value));
      
      // 서버 응답으로 포인트 즉시 갱신
      points.value = response.data.points;
      
      alert(response.data.message || '출석 완료! 100포인트가 지급되었습니다.');
    } catch (error) {
      console.error('출석 실패:', error);
      alert('로그인 세션이 만료되었거나 서버 오류가 발생했습니다.');
    }
  } else {
    alert('이미 오늘 출석하셨습니다.');
  }
};

onMounted(async () => {
  // 모든 토큰 키를 'token'으로 통일
  const token = localStorage.getItem('token');
  if (!token) return;

  try {
    const response = await axios.get('http://127.0.0.1:8000/accounts/attendance/status/', {
      headers: { Authorization: `Bearer ${token}` }
    });

    points.value = response.data.points; 
  } catch (error) {
    console.error('데이터 동기화 실패:', error);
  }
});
</script>

<style scoped>
.stamp-overlay-horizontal {
  width: 300px;
  display: flex;
  flex-direction: row;
  justify-content: space-between;
  padding: 10px;
}
.stamp-box-horizontal {
  width: 35px;
  height: 35px;
  border: 2px solid #ccc;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  color: #666;
  transition: all 0.3s;
}
.stamp-box-horizontal.active {
  background: #007bff;
  border-color: #007bff;
  color: white;
}
</style>