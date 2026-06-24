// src/api/index.js
import axios from 'axios'

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api/v1/', // 포트 번호 8000 확인
})

// 요청을 보내기 전에 로컬 스토리지 등에 있는 토큰을 헤더에 자동으로 추가
api.interceptors.request.use(
  (config) => {
    // 1. 기존 'token' 대신 'access_token'으로 가져오도록 수정
    const token = localStorage.getItem('access_token') 
    
    if (token) {
      // 2. 백엔드 설정에 따라 Token 또는 Bearer를 사용 (기존에 Bearer를 쓰셨으므로 맞춰서 수정)
      config.headers.Authorization = `Bearer ${token}` 
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

export default api