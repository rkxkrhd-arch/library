<template>
  <div class="container mt-5 text-center">
    <h2 class="mb-5">출석체크 이벤트</h2>
    <p class="text-accent fw-bold mb-3">포인트를 모아 커뮤니티에 사용할 수 있는 이모티콘을 획득하세요!</p>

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
import api from '@/api';

const points = ref(0);
const weekDays = ref([
  { name: '월', checked: false }, { name: '화', checked: false },
  { name: '수', checked: false }, { name: '목', checked: false },
  { name: '금', checked: false }, { name: '토', checked: false },
  { name: '일', checked: false }
]);

// 출석 상태를 업데이트하는 함수 (중복 사용을 위해 분리)
const updateAttendanceUI = (attendance_days) => {
  // 백엔드에서 받은 배열: [true, false, true, ...] (월~일 순서)
  if (!attendance_days || !Array.isArray(attendance_days)) return;

  weekDays.value = weekDays.value.map((day, index) => ({
    ...day,
    // 해당 요일의 인덱스 값을 가져와서 checked에 할당
    checked: attendance_days[index] 
  }));
};

const fetchData = async () => {
  try {
    const response = await api.get('/accounts/attendance/status/');
    points.value = response.data.points;
    
    // 서버 응답의 attendance_days 배열을 전달
    updateAttendanceUI(response.data.attendance_days);
  } catch (error) {
    console.error('데이터 동기화 실패:', error);
  }
};

const checkAttendance = async () => {
  try {
    const response = await api.post('/accounts/attendance/');
    
    // 성공 시 포인트 갱신 및 UI 업데이트
    points.value = response.data.points;
    
    // ⭐️ 핵심 수정: attended_days -> attendance_days 로 백엔드와 이름 맞추기!
    updateAttendanceUI(response.data.attendance_days || []);
    
    // 포인트 갱신 알림
    localStorage.setItem('points', points.value);
    window.dispatchEvent(new Event('login-event'));

    alert(response.data.message || '출석 완료!');
  } catch (error) {
    if (error.response?.status === 400) {
      alert('오늘은 이미 출석하셨습니다!');
    } else {
      console.error('출석 실패:', error);
    }
  }
};

onMounted(() => {
  fetchData();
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
  background: var(--brand-gold);
  border-color: var(--brand-gold);
  color: white;
}
</style>