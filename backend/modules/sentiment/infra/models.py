from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator


class DailyMarketTemperature(models.Model):
    """
    시장 단위 요약(캐시) 테이블
    - date 기준으로 하루 1건
    """
    date = models.DateField(unique=True)

    market_temperature = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    # 당일 전체 sample_count 합 (원천: StockDailyMarketTemperature.sample_count 합)
    sample_count = models.PositiveIntegerField(default=0)

    # 분포는 "종목 수" 기준
    positive_count = models.PositiveIntegerField(default=0)
    neutral_count = models.PositiveIntegerField(default=0)
    negative_count = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-date",)

    def __str__(self) -> str:
        return f"{self.date} ({self.market_temperature})"


class StockDailyMarketTemperature(models.Model):
    stock = models.ForeignKey(
        "assets.Stock",
        on_delete=models.CASCADE,
        related_name="daily_market_temperature",
    )
    date = models.DateField()

    bearish_prob = models.FloatField()
    neutral_prob = models.FloatField()
    bullish_prob = models.FloatField()

    market_temperature = models.PositiveSmallIntegerField()
    sample_count = models.PositiveIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("stock", "date")

