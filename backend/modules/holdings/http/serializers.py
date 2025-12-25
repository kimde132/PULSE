"""
Holdings HTTP serializers (Portfolio)
"""

from rest_framework import serializers
from modules.holdings.infra.models import Portfolio
from modules.assets.infra.models import StockDaily


class PortfolioSerializer(serializers.ModelSerializer):
    stock_name = serializers.CharField(source='stock.stock_name', read_only=True)
    current_price = serializers.SerializerMethodField()
    sector = serializers.CharField(source='stock.industry.industry_name', read_only=True, default="기타")

    class Meta:
        model = Portfolio
        fields = ['id', 'stock', 'stock_name', 'quantity', 'current_price', 'sector']

    # [핵심 로직] 가장 최신 날짜의 종가를 조회하는 함수
    def get_current_price(self, obj):
        try:
            # obj.stock : 포트폴리오와 연결된 주식
            # .daily_data : models.py에서 related_name='daily_data'로 설정함
            # .order_by('-date').first() : 날짜 내림차순(최신순) 정렬 후 첫 번째 데이터
            latest_daily = obj.stock.daily_data.order_by('-date').first()
            
            if latest_daily:
                return latest_daily.close_price
            return 0 # 데이터가 없으면 0원 처리
        except Exception:
            return 0
