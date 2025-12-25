from rest_framework import serializers
from modules.assets.infra.models import Stock, StockDaily

class StockSerializer(serializers.ModelSerializer):
    # 1. DB에는 없지만 필요한 계산된 필드들 정의
    current_price = serializers.SerializerMethodField()
    change_rate = serializers.SerializerMethodField()
    sentiment_score = serializers.SerializerMethodField()
    
    # 2. 업종 ID 대신 업종명(String)을 보여주기 위해
    industry = serializers.CharField(source='industry.industry_name', read_only=True, default="기타")

    class Meta:
        model = Stock

        fields = [
            'stock_id', 'stock_name', 'market_cap', 
            'industry', 'current_price', 'change_rate', 
            'sentiment_score'
        ]

    # --- 계산 로직 (StockHomeSerializer와 동일) ---

    def get_current_price(self, obj):
        # views.py에서 prefetch_related를 안 썼을 수도 있으므로 안전하게 조회
        latest = obj.daily_data.order_by('-date').first()
        return latest.close_price if latest else 0

    def get_change_rate(self, obj):
        latest = obj.daily_data.order_by('-date').first()
        return latest.change_rate if latest else 0.0

    def get_sentiment_score(self, obj):
        try:
            latest_temp = obj.daily_market_temperature.order_by('-date').first()
            return latest_temp.market_temperature if latest_temp else 50
        except Exception:
            return 50

class StockHomeSerializer(serializers.ModelSerializer):
    price = serializers.SerializerMethodField()
    change_rate = serializers.SerializerMethodField()
    volume = serializers.SerializerMethodField()
    trend = serializers.SerializerMethodField() # [추가]
    sentiment_score = serializers.SerializerMethodField()    

    class Meta:
        model = Stock
        fields = ['stock_id', 'stock_name', 'price', 'change_rate', 'volume', 'trend', 'sentiment_score',]

    def get_price(self, obj):
        # daily_data는 related_name입니다.
        # 정렬이 -date(최신순)로 되어있다고 가정하고 첫 번째 데이터를 가져옵니다.
        latest = obj.daily_data.first()
        return latest.close_price if latest else 0
    
    def get_sentiment_score(self, obj):
        try:
            # 해당 종목의 감정 점수 데이터 중 최신값
            latest_temp = obj.daily_market_temperature.order_by('-date').first()
            return latest_temp.market_temperature if latest_temp else 50 # 없으면 50(중립)
        except Exception:
            return 50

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