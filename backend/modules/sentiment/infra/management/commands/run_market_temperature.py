"""
Management command: run_market_temperature
특정 날짜의 TossComment를 ML 모델로 분석하여 종목별/시장별 온도를 계산하고 저장합니다.
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from datetime import date, datetime

from modules.assets.infra.models import Stock
from modules.media.infra.models import TossComment
from modules.sentiment.infra.models import StockDailyMarketTemperature, DailyMarketTemperature
from modules.sentiment.infra.repositories import (
    infer_market_temperature,
    upsert_daily_market_temperature,
)
from modules.sentiment.domain.temperature_calculator import probas_to_temperature


class Command(BaseCommand):
    help = '특정 날짜의 TossComment를 분석하여 종목별/시장별 온도를 계산하고 저장합니다.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--date',
            type=str,
            help='분석할 날짜 (YYYY-MM-DD 형식). 생략 시 오늘 날짜 사용'
        )
        parser.add_argument(
            '--stock',
            type=str,
            help='특정 종목코드만 분석 (예: --stock 005930)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='실제 저장하지 않고 시뮬레이션만 실행'
        )

    def handle(self, *args, **options):
        date_str = options.get('date')
        stock_id = options.get('stock')
        dry_run = options.get('dry_run', False)

        # 날짜 파싱
        if date_str:
            try:
                target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                self.stdout.write(
                    self.style.ERROR(f'❌ 날짜 형식이 올바르지 않습니다. YYYY-MM-DD 형식을 사용하세요. 입력: {date_str}')
                )
                return
        else:
            target_date = timezone.localdate()

        self.stdout.write(
            self.style.SUCCESS(f'🚀 시장 온도 분석 시작 (날짜: {target_date})')
        )

        if dry_run:
            self.stdout.write(self.style.WARNING('⚠️  DRY-RUN 모드: 실제 저장하지 않습니다.'))

        # 종목 필터링
        if stock_id:
            stocks = Stock.objects.filter(stock_id=stock_id)
            if not stocks.exists():
                self.stdout.write(self.style.ERROR(f'❌ 종목코드 "{stock_id}"를 찾을 수 없습니다.'))
                return
        else:
            stocks = Stock.objects.all()

        processed_count = 0
        skipped_count = 0
        updated_stocks = []

        # 종목별 온도 계산
        for stock in stocks:
            # 해당 날짜의 댓글만 필터링 (written_at의 날짜 부분)
            comments_qs = TossComment.objects.filter(
                stock=stock,
                written_at__date=target_date
            )

            comment_texts = list(comments_qs.values_list('comment', flat=True))

            if not comment_texts:
                skipped_count += 1
                continue

            self.stdout.write(
                f'📊 [{stock.stock_name} ({stock.stock_id})] 댓글 {len(comment_texts)}개 분석 중...'
            )

            # 확률 합산
            probs_sum = {"bearish": 0.0, "neutral": 0.0, "bullish": 0.0}

            for text in comment_texts:
                if not text.strip():
                    continue
                try:
                    result = infer_market_temperature(text)
                    probas = result["probas"]
                    for k in probs_sum:
                        probs_sum[k] += probas[k]
                except Exception as e:
                    self.stdout.write(f'  ⚠️  추론 실패: {str(e)[:100]}')
                    continue

            # 평균 확률 계산
            sample_count = len(comment_texts)
            if sample_count == 0:
                continue

            avg_probas = {
                k: v / sample_count
                for k, v in probs_sum.items()
            }

            # 온도 계산 (평균 확률에서 온도 변환)
            market_temp = probas_to_temperature(avg_probas)

            if dry_run:
                self.stdout.write(
                    f'  [DRY-RUN] 저장 예정:\n'
                    f'    - bearish_prob: {avg_probas["bearish"]:.4f}\n'
                    f'    - neutral_prob: {avg_probas["neutral"]:.4f}\n'
                    f'    - bullish_prob: {avg_probas["bullish"]:.4f}\n'
                    f'    - market_temperature: {market_temp}\n'
                    f'    - sample_count: {sample_count}'
                )
                updated_stocks.append(stock.stock_id)
                processed_count += 1
                continue

            # StockDailyMarketTemperature upsert (idempotent)
            with transaction.atomic():
                StockDailyMarketTemperature.objects.update_or_create(
                    stock=stock,
                    date=target_date,
                    defaults={
                        "bearish_prob": avg_probas["bearish"],
                        "neutral_prob": avg_probas["neutral"],
                        "bullish_prob": avg_probas["bullish"],
                        "market_temperature": market_temp,
                        "sample_count": sample_count,
                    },
                )

            updated_stocks.append(stock.stock_id)
            processed_count += 1
            self.stdout.write(
                self.style.SUCCESS(
                    f'  ✅ 저장 완료 (온도: {market_temp}, 샘플: {sample_count}개)'
                )
            )

        # 시장 전체 온도 집계 (종목별 데이터를 기반으로)
        if not dry_run and processed_count > 0:
            self.stdout.write(f'\n📈 시장 전체 온도 집계 중...')
            try:
                upsert_daily_market_temperature(target_date)
                self.stdout.write(self.style.SUCCESS('  ✅ 시장 전체 온도 집계 완료'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  ❌ 시장 전체 온도 집계 실패: {str(e)}'))
        elif dry_run:
            self.stdout.write(f'\n[DRY-RUN] 시장 전체 온도 집계 예정 (종목 {processed_count}개 기반)')

        # 최종 결과
        self.stdout.write('\n' + '=' * 50)
        self.stdout.write(
            self.style.SUCCESS(
                f'✅ 분석 완료!\n'
                f'   - 처리된 종목: {processed_count}개\n'
                f'   - 스킵된 종목: {skipped_count}개\n'
                f'   - 날짜: {target_date}'
            )
        )
        if updated_stocks:
            self.stdout.write(f'   - 업데이트된 종목: {", ".join(updated_stocks[:10])}')
            if len(updated_stocks) > 10:
                self.stdout.write(f'     ... 외 {len(updated_stocks) - 10}개')
