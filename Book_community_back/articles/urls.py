from django.urls import path
from . import views

# app_name을 지정해두면 다른 앱의 url 이름과 충돌하는 것을 방지할 수 있습니다.
app_name = 'articles'

urlpatterns = [
    # ==========================
    # 게시글 (Article) 관련 URL
    # ==========================
    path('', views.article_list, name='article_list'),
    path('<int:article_pk>/', views.article_detail, name='article_detail'),
    path('<int:article_pk>/likes/', views.like_article, name='like_article'),  # /api/v1/articles/{id}/likes/ (Vue에서 설정한 경로와 맞춤)

    # ==========================
    # 댓글 (Comment) 관련 URL (새로 추가!)
    # ==========================
    # 댓글 작성
    path('<int:article_pk>/comments/', views.comment_create, name='comment_create'),
    
    # 댓글 수정 및 삭제
    path('<int:article_pk>/comments/<int:comment_pk>/', views.comment_detail, name='comment_detail'),
    
    # 댓글 좋아요
    path('<int:article_pk>/comments/<int:comment_pk>/likes/', views.like_comment, name='like_comment'),
]