# # stocks/models.py
# from django.db import models


# class StockDailyMarketTemperature(models.Model):
#     stock = models.ForeignKey(
#         "stocks.Stock",
#         on_delete=models.CASCADE,
#         related_name="daily_market_temperature",
#     )
#     date = models.DateField()

#     bearish_prob = models.FloatField()
#     neutral_prob = models.FloatField()
#     bullish_prob = models.FloatField()

#     market_temperature = models.PositiveSmallIntegerField()
#     sample_count = models.PositiveIntegerField()

#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         unique_together = ("stock", "date")
