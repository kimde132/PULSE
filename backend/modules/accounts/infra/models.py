from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    # 프로필 이미지 (선택 사항)
    # media/profile_images/ 경로에 저장됩니다.
    profile_image = models.ImageField(
        upload_to='profile_images/', 
        blank=True, 
        null=True,
        verbose_name='프로필 이미지'
    )
    
    # 닉네임 등 추가 정보가 필요하면 여기에 작성

    class Meta:
        pass

    def __str__(self):
        return self.username


# 관심 종목 (Watchlist)
class Watchlist(models.Model):
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='watchlists',
        verbose_name='사용자'
    )
    stock = models.ForeignKey(
        'assets.Stock',
        on_delete=models.CASCADE, 
        related_name='watchlists',
        verbose_name='종목'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'watchlist'
        verbose_name = '관심 종목'
        verbose_name_plural = '관심 종목 목록'
        unique_together = ('user', 'stock')

    def __str__(self):
        return f"{self.user.username} - {self.stock.stock_name} (관심)"

