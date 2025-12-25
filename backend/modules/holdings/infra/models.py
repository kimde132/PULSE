from django.db import models

# 보유 종목 (Portfolio)
class Portfolio(models.Model):
    user = models.ForeignKey(
        'accounts.User',  # Changed to reference accounts.User
        on_delete=models.CASCADE, 
        related_name='portfolios',
        verbose_name='사용자'
    )
    # assets 앱의 Stock 모델과 연결
    stock = models.ForeignKey(
        'assets.Stock',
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

