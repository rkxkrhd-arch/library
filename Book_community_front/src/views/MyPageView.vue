<template>
  <div class="container mt-5" style="max-width: 720px;">
    <h2 class="fw-bold mb-4">👤 내 프로필</h2>

    <div class="card p-4 mb-4">
      <div class="d-flex align-items-center flex-wrap gap-3">
        <div class="profile-avatar">
          <img
            v-if="equippedBadge"
            :src="getImageUrl(equippedBadge)"
            alt="badge"
            style="width: 44px; height: 44px; object-fit: contain;"
          >
          <span v-else>📖</span>
        </div>
        <div class="flex-grow-1">
          <p class="fs-4 fw-bold mb-0" :style="getNicknameStyle()">{{ nickname }}</p>
          <p class="text-muted mb-0">@{{ username }}</p>
        </div>
        <router-link to="/event" class="point-pill text-decoration-none" title="포인트 적립하러 가기">
          🪙 {{ points }} pt
        </router-link>
      </div>
    </div>

    <div class="card p-4">
      <h5 class="fw-bold mb-3">🎒 구매한 아이템</h5>
      <div v-if="purchasedItems && purchasedItems.length > 0">
        <div
          v-for="item in purchasedItems"
          :key="item.id"
          class="d-flex align-items-center gap-3 py-3 border-bottom item-row"
        >
          <img :src="getImageUrl(item.item_name)" :alt="item.item_name" style="width: 56px; height: 56px; object-fit: contain;">
          <div class="flex-grow-1">
            <strong>{{ item.item_name }}</strong>
          </div>
          <button class="btn btn-sm btn-outline-primary" @click="applyItem(item)">적용하기</button>
        </div>
      </div>
      <div v-else class="text-center text-muted py-4">
        <p class="mb-2">아직 구매한 아이템이 없어요.</p>
        <router-link to="/shop" class="btn btn-sm btn-primary">🏬 상점 둘러보기</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '@/api'; // ⭐️ 일반 axios 대신 우리가 만든 똑똑한 api를 가져옵니다!

const nickname = ref('');
const username = ref('');
const points = ref(0);
const equippedBadge = ref('');
const equippedColor = ref('');
const purchasedItems = ref([]);

// 1. 이미지 매핑 객체 (아이템이 늘어나면 여기만 추가하세요!)
const itemImageMap = {
  "속독의 정파": "Badge1.png",
  "SF장르 섭렵": "Badge2.png",
  "북 콜렉터": "Badge3.png",
  "닉네임 색상: 레드": "NickColor1.png",
  "닉네임 색상: 블루": "NickColor2.png",
  "닉네임 색상: 골드": "NickColor3.png",
};

const getImageUrl = (itemName) => {
  const fileName = itemImageMap[itemName] || "default.png";
  const path = `/src/assets/${fileName}`;
  
  // import.meta.glob 설정 확인
  const images = import.meta.glob('@/assets/*.{png,jpg,jpeg}', { eager: true });
  return images[path] ? images[path].default : '';
};

// 2. 색상 매핑 객체 (백엔드에서 오는 값과 CSS 색상 이름 매핑)
const colorMap = {
  "닉네임 색상: 레드": "red",
  "닉네임 색상: 블루": "blue",
  "닉네임 색상: 골드": "gold"
};

const getNicknameStyle = () => {
  const colorName = colorMap[equippedColor.value] || 'var(--color-text)';
  return { color: colorName, fontWeight: 'bold' };
};

const fetchData = async () => {
  try {
    // ⭐️ axios 대신 api를 사용하므로 직접 access_token을 꺼낼 필요가 없습니다!
    
    // 유저 정보 가져오기 (기본 URL이 api.js에 설정되어 있으므로 뒷부분만 적습니다)
    const userRes = await api.get('/accounts/user/');
    nickname.value = userRes.data.nickname;
    username.value = userRes.data.username;
    equippedBadge.value = userRes.data.equipped_badge || '';
    equippedColor.value = userRes.data.equipped_color || '';
    points.value = userRes.data.points ?? 0;

    // 네비게이션 바의 포인트 표시와 동기화
    localStorage.setItem('points', points.value);

    // 구매한 아이템 목록 가져오기
    const purchaseRes = await api.get('/accounts/mypage/purchases/');
    purchasedItems.value = purchaseRes.data;
  } catch (error) {
    console.error('데이터 로드 실패:', error);
  }
};

const applyItem = async (item) => {
  try {
    // ⭐️ 여기서도 토큰과 헤더 설정 로직을 통째로 날리고 깔끔하게 통신합니다!
    await api.post('/accounts/apply-item/', { item_name: item.item_name });
    
    alert(`${item.item_name} 적용 성공!`);
    
    // 알림창이 뜨고 난 뒤, 데이터를 다시 받아와서 상단 프로필 화면을 동기화시킵니다!
    await fetchData();
  } catch (error) {
    console.error(error);
    alert('아이템 적용 실패');
  }
};

onMounted(fetchData);
</script>

<style scoped>
.profile-avatar {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: var(--color-surface-alt);
  border: 1px solid var(--color-border);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.8rem;
  flex-shrink: 0;
}
.item-row:last-child {
  border-bottom: none !important;
}
</style>