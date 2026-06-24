<template>
  <div class="container mt-5">
    <h2 class="fw-bold mb-4">내 프로필</h2>
    <div class="card p-4 shadow-sm">
      
      <div class="mb-3">
        <label class="fw-bold text-muted">닉네임</label>
        <div class="d-flex align-items-center gap-2 mt-1">
          <img 
            v-if="equippedBadge" 
            :src="getImageUrl(equippedBadge)" 
            alt="badge" 
            style="width: 28px; height: 28px; object-fit: contain;"
          >
          <p class="fs-5 mb-0" :style="getNicknameStyle()">{{ nickname }}</p>
        </div>
      </div>
      
      <hr>
      <div class="mb-3">
        <label class="fw-bold text-muted">아이디</label>
        <p class="fs-5">{{ username }}</p>
      </div>

      <div class="card mt-4 p-4 shadow-sm">
        <h4 class="mb-3">구매한 아이템</h4>
        <div v-if="purchasedItems && purchasedItems.length > 0">
          <div v-for="item in purchasedItems" :key="item.id" class="d-flex align-items-center mb-3 p-2 border-bottom">
            <img :src="getImageUrl(item.item_name)" :alt="item.item_name" style="width: 60px; height: 60px; object-fit: contain; margin-right: 20px;">
            <div class="flex-grow-1">
              <strong>{{ item.item_name }}</strong>
            </div>
            <button class="btn btn-sm btn-success" @click="applyItem(item)">적용하기</button>
          </div>
        </div>
        <p v-else>구매한 아이템이 없습니다.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import axios from 'axios'; // 본인의 axios 인스턴스 경로로 매핑하세요

const purchasedItems = ref([]);
const nickname = ref('');
const username = ref('');

// 현재 착용한 아이템 상태 저장 반응형 변수
const equippedBadge = ref('');
const equippedColor = ref('');

const images = import.meta.glob('@/assets/*.{png,jpg,jpeg}', { eager: true });
const getImageUrl = (itemName) => {
  let fileName = "default.png";
  if (itemName === "속독의 정파") fileName = "Badge1.png";
  else if (itemName === "SF장르 섭렵") fileName = "Badge2.png";
  else if (itemName === "닉네임 색상: 레드") fileName = "red_color.png";
  
  const path = `/src/assets/${fileName}`;
  return images[path] ? images[path].default : '';
};

// 장착한 색상에 맞춰 스타일을 반환하는 함수
const getNicknameStyle = () => {
  if (equippedColor.value === "닉네임 색상: 레드") {
    return { color: 'red', fontWeight: 'bold' };
  }
  return { color: '#000000' };
};

const fetchData = async () => {
  try {
    const token = localStorage.getItem('token');
    const config = { headers: { Authorization: `Bearer ${token}` } };
    
    // 유저 정보 가져올 때 백엔드에서 보낸 장착 정보 바인딩
    const userRes = await axios.get('http://127.0.0.1:8000/accounts/user/', config);
    nickname.value = userRes.data.nickname;
    username.value = userRes.data.username;
    equippedBadge.value = userRes.data.equipped_badge || '';
    equippedColor.value = userRes.data.equipped_color || '';

    const purchaseRes = await axios.get('http://127.0.0.1:8000/accounts/mypage/purchases/', config);
    purchasedItems.value = purchaseRes.data;
  } catch (error) {
    console.error('데이터 로드 실패:', error);
  }
};

const applyItem = async (item) => {
  try {
    const token = localStorage.getItem('token');
    await axios.post(
      'http://127.0.0.1:8000/accounts/apply-item/',
      { item_name: item.item_name },
      { headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' } }
    );
    
    alert(`${item.item_name} 적용 성공!`);
    
    // 🔥 핵심: 알림창이 뜨고 난 뒤, 데이터를 다시 받아와서 상단 프로필 화면을 동기화시킵니다!
    await fetchData();
  } catch (error) {
    alert('아이템 적용 실패');
  }
};

onMounted(fetchData);
</script>