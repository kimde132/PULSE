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

    def __str__(self):
        return self.username


# 보유 종목 (Portfolio)
class Portfolio(models.Model):
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='portfolios',
        verbose_name='사용자'
    )
    # stocks 앱의 Stock 모델과 연결 (문자열로 참조하여 순환 참조 방지)
    stock = models.ForeignKey(
        'stocks.Stock', 
        on_delete=models.CASCADE, 
        related_name='portfolios',
        verbose_name='종목'
    )
    quantity = models.IntegerField(
        default=1,
        verbose_name='보유 수량'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'portfolio'
        verbose_name = '보유 종목'
        verbose_name_plural = '보유 종목 목록'
        # 한 유저가 같은 종목을 중복해서 등록하지 못하게 하려면 아래 옵션 추가
        unique_together = ('user', 'stock')

    def __str__(self):
        return f"{self.user.username} - {self.stock.stock_name} ({self.quantity}주)"


# 관심 종목 (Watchlist)
class Watchlist(models.Model):
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='watchlists',
        verbose_name='사용자'
    )
    stock = models.ForeignKey(
        'stocks.Stock', 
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