# books/models.py
from django.db import models
from django.conf import settings

class Book(models.Model):
    title = models.CharField(max_length=255)            # 책 제목
    author = models.CharField(max_length=255)           # 저자
    publisher = models.CharField(max_length=100)        # 출판사
    pub_date = models.DateField()                       # 출간일
    isbn = models.CharField(max_length=13, unique=True) # ISBN (13자리)
    description = models.TextField(blank=True)          # 책 소개
    cover_image = models.URLField()                     # 표지 이미지 URL

    CATEGORY_CHOICES = [
        ('novel', '소설'),
        ('essay', '에세이'),
        ('self_improvement', '자기계발'),
        ('humanities', '인문/사회'),
        ('science', '과학/기술'),
        ('economy', '경제/경영'),
        ('thriller', '스릴러/미스터리'),
        ('history', '역사/문화'),
        ('art', '예술'),
    ]

    category_name = models.CharField(max_length=50, choices=CATEGORY_CHOICES)  # 카테고리
    
    def __str__(self):
        return self.title
    
# 새롭게 추가할 조회 이력 모델
class ViewHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='view_histories')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='viewed_by')
    viewed_at = models.DateTimeField(auto_now_add=True) # 조회한 시간 자동 저장

    class Meta:
        ordering = ['-viewed_at'] # 기본 정렬을 최신순으로 설정