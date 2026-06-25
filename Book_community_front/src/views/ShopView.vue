<template>
  <div class="container mt-5">
    <h2 class="text-center mb-4">🛒 상점</h2>
    <div class="text-center mb-4">
      <p class="fs-4">내 포인트: <strong class="text-primary">{{ userPoints }} pt</strong></p>
    </div>

    <div class="row row-cols-1 row-cols-md-3 g-4">
      <div v-for="item in shopItems" :key="item.id" class="col">
        <div class="card h-100 shadow-sm text-center p-3">
          <img :src="item.image" :alt="item.name" class="card-img-top mx-auto" style="width: 150px; height: 150px; object-fit: contain;">
          <div class="card-body">
            <h5 class="card-title">{{ item.name }}</h5>
            <p class="card-text text-muted">{{ item.price }} pt</p>
            
            <button 
              class="btn w-100"
              :class="isPurchased(item) ? 'btn-secondary' : 'btn-primary'"
              :disabled="isPurchased(item) || userPoints < item.price"
              @click="purchaseItem(item)"
            >
              {{ isPurchased(item) ? '구매 완료' : '구매하기' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import axios from 'axios';

const userPoints = ref(0);
const purchasedItems = ref([]); // 구매 목록 저장용
const shopItems = ref([
  { id: 1, name: '북 콜렉터', price: 2000, image: new URL('@/assets/Badge1.png', import.meta.url).href },
  { id: 2, name: 'SF장르 섭렵', price: 2000, image: new URL('@/assets/Badge2.png', import.meta.url).href },
  { id: 3, name: '속독의 정파', price: 2000, image: new URL('@/assets/Badge3.png', import.meta.url).href },
  { id: 4, name: '닉네임 색상: 레드', price: 1000, image: new URL('@/assets/NickColor1.png', import.meta.url).href },
  { id: 5, name: '닉네임 색상: 블루', price: 1000, image: new URL('@/assets/NickColor2.png', import.meta.url).href },
  { id: 6, name: '닉네임 색상: 골드', price: 1000, image: new URL('@/assets/NickColor3.png', import.meta.url).href },
]);

// 구매 여부 확인 함수
const isPurchased = (item) => {
  return purchasedItems.value.some(p => p.item_name === item.name);
};

const fetchData = async () => {
  const access_token = localStorage.getItem('access_token');
  const headers = { Authorization: `Bearer ${access_token}` };

  try {
    // 1. 유저 정보 (포인트)
    const userRes = await axios.get('http://127.0.0.1:8000/accounts/user/', { headers });
    userPoints.value = userRes.data.points;

    // 2. 구매 목록 불러오기
    const purchaseRes = await axios.get('http://127.0.0.1:8000/accounts/mypage/purchases/', { headers });
    purchasedItems.value = purchaseRes.data;
  } catch (error) {
    console.error('데이터 로드 실패:', error);
  }
};

const purchaseItem = async (item) => {
  try {
    const access_token = localStorage.getItem('access_token');
    const response = await axios.post('http://127.0.0.1:8000/accounts/purchase/', 
      { name: item.name, price: item.price },
      { headers: { Authorization: `Bearer ${access_token}` } }
    );

    alert(`${item.name} 구매 완료!`);

    // 🔥 핵심: 여기서 이벤트를 발생시키면 App.vue가 알아차립니다!
    window.dispatchEvent(new CustomEvent('login-event'));
    
    // 구매 성공 후 fetchData 호출하여 ShopView 화면도 갱신
    await fetchData(); 
  } catch (error) {
    // ... 기존 에러 처리
  }
};

onMounted(() => {
  fetchData();
});
</script>