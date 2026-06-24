# accounts/adapters.py
from allauth.account.adapter import DefaultAccountAdapter

class CustomAccountAdapter(DefaultAccountAdapter):
    def save_user(self, request, user, form, commit=False):
        # 기본 유저 정보(아이디 등)를 먼저 세팅
        user = super().save_user(request, user, form, commit=False)
        
        # 폼(시리얼라이저)에서 넘어온 닉네임을 DB 저장 '전'에 미리 넣어줍니다!
        user.nickname = form.cleaned_data.get('nickname', '')
        
        # 완벽한 상태로 DB에 저장
        user.save()
        return user