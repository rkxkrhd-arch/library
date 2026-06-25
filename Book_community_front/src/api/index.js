// src/api.js (또는 src/api/index.js)

import axios from 'axios'

// 1. 기본 API 인스턴스 생성
const api = axios.create({
  baseURL: 'http://127.0.0.1:8000', // 장고 백엔드 주소 (포트번호 확인)
})

// 2. ⭐️ 핵심: 요청을 보내기 직전에 가로채서 토큰을 무조건 심어주는 인터셉터!
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    
    // 🚨 1. 콘솔창에 진짜 토큰이 잘 꺼내지는지 확인합니다.
    console.log("💡 전송 전 인터셉터 토큰 확인:", token); 

    // 🚨 2. 안전장치: 토큰이 있고, 'undefined'나 'null' 글자가 아닐 때만 헤더에 추가합니다.
    if (token && token !== 'undefined' && token !== 'null') {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
)

export default api