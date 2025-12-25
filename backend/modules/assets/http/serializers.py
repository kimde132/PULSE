from rest_framework import serializers
from modules.assets.infra.models import Stock, StockDaily

class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = '__all__' # stock_id, stock_name 등 모든 필드 포함

class StockHomeSerializer(serializers.ModelSerializer):
    price = serializers.SerializerMethodField()
    change_rate = serializers.SerializerMethodField()
    volume = serializers.SerializerMethodField()
    trend = serializers.SerializerMethodField() # [추가]

    class Meta:
        model = Stock
        # trend 필드가 여기에 꼭 포함되어야 합니다.
        fields = ['stock_id', 'stock_name', 'price', 'change_rate', 'volume', 'trend']

    def get_price(self, obj):
        # daily_data는 related_name입니다.
        # 정렬이 -date(최신순)로 되어있다고 가정하고 첫 번째 데이터를 가져옵니다.
        latest = obj.daily_data.first()
        return latest.close_price if latest else 0

    def get_change_rate(self, obj):
        latest = obj.daily_data.first()
        return latest.change_rate if latest else 0.0

    def get_volume(self, obj):
        latest = obj.daily_data.first()
        return latest.volume if (latest and latest.volume) else 0

    def get_trend(self, obj):
        # 1. 최신 데이터 10개 가져오기 (모델 Meta에 ordering=['-date']가 있다고 가정)
        recent_data = obj.daily_data.all()[:10]
        
        # 2. 데이터가 하나도 없으면 빈 리스트 반환
        if not recent_data:
            return []

        # 3. 가격만 뽑아내기
        prices = [d.close_price for d in recent_data]
        
        # 4. 최신순(오늘->과거)으로 되어있으니, 차트용(과거->오늘)으로 뒤집기
        return prices[::-1]

# 차트 상세 페이지용 시리얼라이저 (기존에 작성한 것 유지)
class StockDailyChartSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockDaily
        fields = ['date', 'close_price']

# Note: PortfolioSerializer moved to modules.holdings.http.serializers