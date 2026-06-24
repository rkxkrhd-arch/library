import { createRouter, createWebHistory } from 'vue-router'

// View 컴포넌트 임포트
import HomeView from '../views/HomeView.vue'
import BookListView from '../views/BookListView.vue'
import SignupView from '../views/SignupView.vue'
import LoginView from '../views/LoginView.vue'
import EventView from '../views/EventView.vue'
import ShopView from '../views/ShopView.vue'
import MyPageView from '../views/MyPageView.vue'
import DeleteAccountView from '../views/DeleteAccountView.vue'
import ChatbotView from '../views/ChatbotView.vue'
import BookDetailView from '../views/BookDetailView.vue'

// 게시판 관련 View 임포트
import ArticleListView from '../views/ArticleListView.vue'
import ArticleDetailView from '../views/ArticleDetailView.vue'
import ArticleCreateView from '../views/ArticleCreateView.vue'
import ArticleUpdateView from '../views/ArticleUpdateView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/books', name: 'books', component: BookListView },
    { path: '/signup', name: 'signup', component: SignupView },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/event', name: 'event', component: EventView },
    { path: '/shop', name: 'ShopView', component: ShopView },
    { path: '/chatbot', name: 'chatbot', component: ChatbotView },
    { path: '/mypage', name: 'MyPage', component: MyPageView },
    { path: '/delete-account', name: 'DeleteAccount', component: DeleteAccountView },
    { path: '/books/:id', name: 'book-detail', component: BookDetailView },
    
    // 게시판 경로들
    { path: '/articles', name: 'ArticleList', component: ArticleListView },
    { path: '/articles/create', name: 'ArticleCreate', component: ArticleCreateView },
    { path: '/articles/:id', name: 'ArticleDetail', component: ArticleDetailView },
    { path: '/articles/:id/edit', name: 'ArticleUpdate', component: ArticleUpdateView },
  ],
})

export default router