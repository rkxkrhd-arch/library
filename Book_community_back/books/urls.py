from django.urls import path
from . import views

urlpatterns = [
    path('recommendations/', views.recommend_books, name='recommend_books'),
    path('chatbot/', views.chatbot_response, name='chatbot_response'),
    path('', views.book_list, name='book_list'),
    path('categories/', views.category_list, name='category_list'),
    path('<int:pk>/', views.book_detail, name='book_detail'),
]
