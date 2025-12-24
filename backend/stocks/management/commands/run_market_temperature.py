from django.core.management.base import BaseCommand
from django.db import transaction
# from django.utils.timezone import now
from django.utils import timezone

from stocks.models import Stock, StockDailyMarketTemperature
from market_temperature.services.temperature_service import infer_market_temperature


class Command(BaseCommand):
    help = "Run daily market temperature inference"

    def handle(self, *args, **options):
        # today = now().date()
        today = timezone.localdate()

        for stock in Stock.objects.all():
            comments = (
                # stock.toss_comments.filter(written_at=today)
                stock.toss_comments
                .values_list("comment", flat=True)
            )

            self.stdout.write(
               f"[DEBUG] stock={stock.pk}, comments={comments.count()}"
            )

            if not comments:
                continue

            probs_sum = {"bearish": 0, "neutral": 0, "bullish": 0}

            for text in comments:
                result = infer_market_temperature(text)
                for k in probs_sum:
                    probs_sum[k] += result["probas"][k]

            count = len(comments)
            avg_probs = {k: v / count for k, v in probs_sum.items()}
            market_temp = infer_market_temperature(comments[0])["market_temperature"]

            with transaction.atomic():
                StockDailyMarketTemperature.objects.update_or_create(
                    stock=stock,
                    date=today,
                    defaults={
                        "bearish_prob": avg_probs["bearish"],
                        "neutral_prob": avg_probs["neutral"],
                        "bullish_prob": avg_probs["bullish"],
                        "market_temperature": market_temp,
                        "sample_count": count,
                    },
                )

        self.stdout.write(self.style.SUCCESS("Daily market temperature updated"))
