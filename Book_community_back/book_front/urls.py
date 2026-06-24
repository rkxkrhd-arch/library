# Book_community_back/book_front/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # 1. API 경로를 맞추기 위해 api/v1/ 접두사 추가
    path('api/v1/books/', include('books.urls')), 
    path('api/v1/articles/', include('articles.urls')),
    
    # 2. 계정 관련 경로
    path('accounts/', include('dj_rest_auth.urls')),
    path('accounts/signup/', include('dj_rest_auth.registration.urls')),
    path('accounts/', include('accounts.urls')),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)