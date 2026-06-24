# accounts/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from dj_rest_auth.registration.serializers import RegisterSerializer
from rest_framework.validators import UniqueValidator
from dj_rest_auth.serializers import LoginSerializer
from articles.models import Article
from .models import User

User = get_user_model()

class CustomRegisterSerializer(RegisterSerializer):
    nickname = serializers.CharField(
        max_length=50,
        validators=[UniqueValidator(queryset=User.objects.all(), message="이미 존재하는 닉네임입니다.")]
    )

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("이미 존재하는 아이디입니다.")
        return value

    def get_cleaned_data(self):
        data = super().get_cleaned_data()
        # 어댑터로 넘겨줄 데이터에 닉네임 추가
        data['nickname'] = self.validated_data.get('nickname', '')
        return data

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'nickname', 'points', 'equipped_badge', 'equipped_color')

class CustomLoginSerializer(LoginSerializer):
    def get_auth_token(self):
        token = super().get_auth_token()
        user = self.user
        print("백엔드에서 닉네임 읽는 중:", user.nickname)
        return {
            'access': token.key if hasattr(token, 'key') else str(token),
            'user': {
                'username': user.username,
                'nickname': user.nickname,
            }
        }

class UserProfileSerializer(serializers.ModelSerializer):
    # 장착 중인 아이템 정보를 포함
    equipped_badge = serializers.CharField(source='profile.equipped_badge.image_url', read_only=True)
    equipped_color = serializers.CharField(source='profile.equipped_color.hex_code', read_only=True)

    class Meta:
        model = User
        fields = ('username', 'equipped_badge', 'equipped_color')

class ArticleSerializer(serializers.ModelSerializer):
    # 작성자의 프로필 정보에서 뱃지와 색상 정보를 가져옴
    user_badge = serializers.CharField(source='user.profile.equipped_badge.image_url', read_only=True)
    user_color = serializers.CharField(source='user.profile.equipped_color.hex_code', read_only=True)
    author = serializers.CharField(source='user.username', read_only=True)
    model = Article

    class Meta:
        model = Article
        fields = ('id', 'title', 'author', 'user_badge', 'user_color', 'date', 'views', 'likes')
