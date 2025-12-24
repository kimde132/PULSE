from django.db import models

class Industry(models.Model):
    industry_id = models.BigAutoField(primary_key=True)
    industry_name = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name='업종명'
    )

    class Meta:
        db_table = 'industry'
        verbose_name = '산업 분류'
        verbose_name_plural = '산업 분류 목록'

    def __str__(self):
        return self.industry_name


class Stock(models.Model):
    stock_id = models.CharField(
        max_length=10, 
        primary_key=True,
        verbose_name='종목코드'
    )
    
    industry = models.ForeignKey(
        Industry, 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='stocks',
        verbose_name='산업 분류'
    )
    
    stock_name = models.CharField(
        max_length=100,
        verbose_name='종목명'
    )
    
    market_cap = models.BigIntegerField(
        default=0,
        verbose_name='시가총액',
        help_text='단위: 원'
    )

    class Meta:
        db_table = 'stock'
        verbose_name = '주식 종목'
        verbose_name_plural = '주식 종목 목록'
        ordering = ['-market_cap'] 

    def __str__(self):
        return f'[{self.stock_id}] {self.stock_name}'
    
class StockDaily(models.Model):
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='daily_data')
    date = models.DateField()
    close_price = models.IntegerField(verbose_name='종가')
    change_rate = models.FloatField(verbose_name='등락률')
    
    # [추가] 일별 시가총액 기록용
    market_cap = models.BigIntegerField(verbose_name='시가총액', null=True) 
    
    # (선택사항) 거래량도 있으면 좋습니다
    volume = models.BigIntegerField(verbose_name='거래량', null=True)

    class Meta:
        unique_together = ('stock', 'date')
        ordering = ['-date']