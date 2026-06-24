# articles/serializers.py
from rest_framework import serializers
from .models import Article, Comment
from django.contrib.auth import get_user_model

User = get_user_model()

class CommentSerializer(serializers.ModelSerializer):
    # 작성자 이름도 함께 보여주기 위해 추가 (선택 사항)
    author_name = serializers.CharField(source='author.username', read_only=True)
    
    class Meta:
        model = Comment
        fields = '__all__'
        # views.py에서 직접 저장하므로, 클라이언트가 필수적으로 입력하지 않아도 되도록 읽기 전용 설정
        read_only_fields = ('article', 'author', 'like_users',)


class ArticleListSerializer(serializers.ModelSerializer):
    # 유저 모델의 nickname을 author_name이라는 이름으로 가져옵니다.
    author_name = serializers.CharField(source='author.nickname', read_only=True)
    likes_count = serializers.IntegerField(source='like_users.count', read_only=True)
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    author_badge = serializers.CharField(source='author.equipped_badge', read_only=True)
    author_color = serializers.CharField(source='author.equipped_color', read_only=True)

    class Meta:
        model = Article
        # ❌ 기존 오타: 'author_nickname' 
        # ⭕ 수정: 'author_name'으로 정확히 매칭하고, 누락된 'created_at'도 추가합니다.
        fields = (
            'id', 'title', 'views', 'created_at',
            'author_name', 'author_badge', 'author_color', 
            'likes_count', 'comment_count'
        )

class ArticleSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.nickname', read_only=True)
    author_badge = serializers.CharField(source='author.equipped_badge', read_only=True)
    author_color = serializers.CharField(source='author.equipped_color', read_only=True)
    likes_count = serializers.IntegerField(source='like_users.count', read_only=True)
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    
    # ⭕ 새로 세팅한 위의 CommentSerializer를 사용하여 댓글 목록을 매칭합니다.
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'content', 'views', 'created_at', 'image',
            'author', 'author_name', 'author_badge', 'author_color', 
            'likes_count', 'comment_count', 'like_users', 'comments'
        ]

class CommentSerializer(serializers.ModelSerializer):
    # ⭕ 꼬여버린 author 관계를 명시적으로 풀어내기 위해 CharField(source=...) 대신 SerializerMethodField를 사용합니다.
    # 이렇게 하면 DB의 author(User 모델) 오브젝트에서 안전하게 값을 추출할 수 있습니다.
    author_name = serializers.SerializerMethodField()
    author_badge = serializers.SerializerMethodField()
    author_color = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        # 💡 author 필드는 기본 username 문자열이 남도록 fields에 포함하되, 
        # 우리가 화면에 뿌릴 커스텀 필드(author_name, author_badge, author_color)를 명시합니다.
        fields = [
            'id', 'content', 'created_at', 'article', 'author', 
            'author_name', 'author_badge', 'author_color', 'like_users'
        ]
        read_only_fields = ('article', 'author', 'like_users',)

    # ⭕ 안전하게 유저의 닉네임을 가져오는 함수
    def get_author_name(self, obj):
        if obj.author and hasattr(obj.author, 'nickname') and obj.author.nickname:
            return obj.author.nickname
        return obj.author.username if obj.author else "익명"

    # ⭕ 안전하게 유저의 장착 뱃지를 가져오는 함수
    def get_author_badge(self, obj):
        if obj.author and hasattr(obj.author, 'equipped_badge'):
            return obj.author.equipped_badge
        return None

    # ⭕ 안전하게 유저의 닉네임 색상을 가져오는 함수
    def get_author_color(self, obj):
        if obj.author and hasattr(obj.author, 'equipped_color'):
            return obj.author.equipped_color
        return None