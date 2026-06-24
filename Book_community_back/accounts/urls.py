from django.urls import path
from . import views

# 회원가입/로그인 URL은 최상위 urls.py에서 dj-rest-auth로 연결되어 있습니다.
# 여기서는 커스텀 API만 연결합니다.
urlpatterns = [
    path('user/', views.user_info, name='user_info'),
    path('attendance/status/', views.attendance_status, name='attendance_status'),
    path('attendance/', views.attendance_check, name='attendance_check'),
    path('mypage/purchases/', views.purchase_list, name='purchase_list'),
    path('purchase/', views.purchase_item, name='purchase_item'),
    path('apply-item/', views.apply_item, name='apply-item'),
]