from django.db import models
from django.conf import settings
from books.models import Book


class Article(models.Model):
    # 1. 글 pk (Django가 'id' 필드로 자동 생성하므로 생략)
    
    # 2. 제목 및 내용
    title = models.CharField(max_length=100)
    content = models.TextField()
    
    # 3. 글 작성자 (User 모델과의 관계)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='articles')
    
    # 4. 작성 시각 및 수정 시각
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True) # 관리용으로 추가해두면 좋습니다.
    
    # 5. 이미지 첨부 (빈 값 허용)
    image = models.ImageField(upload_to='articles/', blank=True, null=True)
    
    # 6. 조회수 (기본값 0)
    views = models.IntegerField(default=0) 
    
    # 7. 게시글 추천 (유저들과의 다대다 관계)
    like_users = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='like_articles', blank=True)

    linked_book = models.ForeignKey(Book, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles')

    def __str__(self):
        return self.title


class Comment(models.Model):
    # 2. 어떤 게시글의 댓글인지 연결
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    
    # 3. 댓글 작성자
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    
    # 4. 댓글 내용
    content = models.TextField()
    
    # 5. 댓글 작성 시간
    created_at = models.DateTimeField(auto_now_add=True)
    
    # 6. 댓글 이미지 첨부 (필요 없으시면 이 라인을 삭제하세요)
    image = models.ImageField(upload_to='comments/', blank=True, null=True)
    
    # 7. 댓글 추천 (유저들과의 다대다 관계)
    like_users = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='like_comments', blank=True)

    def __str__(self):
        return f'{self.author.username}의 댓글: {self.content[:10]}'