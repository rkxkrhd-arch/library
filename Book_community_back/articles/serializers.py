# articles/serializers.py
from rest_framework import serializers
from .models import Article, Comment
from django.contrib.auth import get_user_model
from books.serializers import BookSerializer
from books.models import Book  # ⭐️ Book 모델 임포트 추가!

User = get_user_model()

# 1. 완벽한 버전의 CommentSerializer (최상단 배치)
class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.SerializerMethodField()
    author_badge = serializers.SerializerMethodField()
    author_color = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            'id', 'content', 'created_at', 'article', 'author', 
            'author_name', 'author_badge', 'author_color', 'like_users'
        ]
        read_only_fields = ('article', 'author', 'like_users',)

    def get_author_name(self, obj):
        if obj.author and hasattr(obj.author, 'nickname') and obj.author.nickname:
            return obj.author.nickname
        return obj.author.username if obj.author else "익명"

    def get_author_badge(self, obj):
        if obj.author and hasattr(obj.author, 'equipped_badge'):
            return obj.author.equipped_badge
        return None

    def get_author_color(self, obj):
        if obj.author and hasattr(obj.author, 'equipped_color'):
            return obj.author.equipped_color
        return None


# 2. 게시글 목록 조회용 시리얼라이저
class ArticleListSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.nickname', read_only=True)
    likes_count = serializers.IntegerField(source='like_users.count', read_only=True)
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    author_badge = serializers.CharField(source='author.equipped_badge', read_only=True)
    author_color = serializers.CharField(source='author.equipped_color', read_only=True)

    class Meta:
        model = Article
        fields = (
            'id', 'title', 'views', 'created_at',
            'author_name', 'author_badge', 'author_color', 
            'likes_count', 'comment_count'
        )
        

# 3. 게시글 상세 조회 및 생성/수정용 시리얼라이저
class ArticleSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.nickname', read_only=True)
    author_badge = serializers.CharField(source='author.equipped_badge', read_only=True)
    author_color = serializers.CharField(source='author.equipped_color', read_only=True)
    likes_count = serializers.IntegerField(source='like_users.count', read_only=True)
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    
    # ⭐️ 화면에 뿌려줄 때 책 정보를 통째로 담아주기 위한 필드
    linked_book = BookSerializer(read_only=True)
    
    # ⭐️ 글 작성 시 프론트엔드에서 id를 받아 Book 객체와 연결해주는 마법의 코드
    linked_book_id = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.all(), 
        source='linked_book', 
        write_only=True, 
        required=False,
        allow_null=True
    )
    
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'content', 'views', 'created_at', 'image',
            'author', 'author_name', 'author_badge', 'author_color', 
            'likes_count', 'comment_count', 'like_users', 'comments',
            'linked_book', 'linked_book_id',
        ]
        read_only_fields = ('author',)