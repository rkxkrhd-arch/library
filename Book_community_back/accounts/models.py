from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    # AbstractUser가 username, password, email 등을 기본 제공합니다.
    # 비밀번호 암호화도 장고 내부적으로 자동 처리됩니다.
    
    nickname = models.CharField(max_length=50, unique=True)
    points = models.IntegerField(default=0)
    equipped_badge = models.CharField(max_length=100, null=True, blank=True, default="")
    equipped_color = models.CharField(max_length=100, null=True, blank=True, default="")

    def __str__(self):
        return self.username
    
class Attendance(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)

    class Meta:
        # 같은 날에 중복 출석 방지를 위해 설정
        unique_together = ('user', 'date')

class Purchase(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    item_name = models.CharField(max_length=100)
    purchased_at = models.DateTimeField(auto_now_add=True)

class Item(models.Model):
    item_name = models.CharField(max_length=100)
    type = models.CharField(max_length=50) # 예: 'badge', 'color'
    price = models.IntegerField()

    def __str__(self):
        return self.item_name