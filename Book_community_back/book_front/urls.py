from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView

from accounts import views as accounts_views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # 1. API 경로를 맞추기 위해 api/v1/ 접두사 추가
    path('api/v1/books/', include('books.urls')), 
    path('api/v1/articles/', include('articles.urls')),
    
    # 2. 계정 관련 경로
    path('accounts/login/', accounts_views.login, name='login'),
    # access 토큰 갱신용 엔드포인트 (refresh 토큰으로 새 access 발급)
    path('accounts/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('accounts/', include('dj_rest_auth.urls')),
    path('accounts/signup/', include('dj_rest_auth.registration.urls')),
    path('accounts/', include('accounts.urls')),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)