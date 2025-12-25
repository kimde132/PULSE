from rest_framework import serializers
from .models import Stock, StockDaily, StockDailyMarketTemperature, News # StockDaily 임포트 확인
from accounts.models import Portfolio
from integrations.youtube.models import TossComment

class StockSerializer(serializers.ModelSerializer):
    # 1. DB에는 없지만 필요한 계산된 필드들 정의
    current_price = serializers.SerializerMethodField()
    change_rate = serializers.SerializerMethodField()
    sentiment_score = serializers.SerializerMethodField()
    
    # 2. 업종 ID 대신 업종명(String)을 보여주기 위해
    industry = serializers.CharField(source='industry.industry_name', read_only=True, default="기타")

    class Meta:
        model = Stock
        # __all__ 대신 필요한 필드를 명시해주는 것이 좋습니다.
        # 여기에 적힌 이름대로 프론트엔드에 전달됩니다.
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
    industry = serializers.CharField(source='industry.industry_name', read_only=True, default="기타")

    class Meta:
        model = Stock
        # trend 필드가 여기에 꼭 포함되어야 합니다.
        fields = ['stock_id', 'stock_name', 'price', 'change_rate', 'volume', 'trend', 'sentiment_score', 'industry']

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
    
    def get_sentiment_score(self, obj):
        try:
            # 해당 종목의 감정 점수 데이터 중 최신값
            latest_temp = obj.daily_market_temperature.order_by('-date').first()
            return latest_temp.market_temperature if latest_temp else 50 # 없으면 50(중립)
        except Exception:
            return 50
        

# 차트 상세 페이지용 시리얼라이저 (감정 점수 포함)
class StockDailyChartSerializer(serializers.ModelSerializer):
    sentiment_score = serializers.SerializerMethodField()
    
    class Meta:
        model = StockDaily
        fields = ['date', 'close_price', 'sentiment_score']
    
    def get_sentiment_score(self, obj):
        """
        해당 날짜의 감정 점수를 조회
        prefetch_related로 가져온 데이터를 직접 사용
        """
        try:
            # prefetch_related로 가져온 데이터 사용
            # obj.stock.daily_market_temperature.all()은 이미 prefetch된 데이터
            temp_list = list(obj.stock.daily_market_temperature.all())
            
            # 정확한 날짜 매칭
            for temp in temp_list:
                if temp.date == obj.date:
                    return temp.market_temperature
            
            # 정확한 날짜가 없으면 가장 가까운 날짜의 감정 점수 사용
            # 1. 먼저 과거 날짜 중 가장 최근 것 찾기
            closest_past = None
            for temp in temp_list:
                if temp.date <= obj.date:
                    if closest_past is None or temp.date > closest_past.date:
                        closest_past = temp
            
            # 2. 과거 날짜가 없으면 미래 날짜 중 가장 가까운 것 찾기
            if closest_past is None:
                closest_future = None
                for temp in temp_list:
                    if temp.date > obj.date:
                        if closest_future is None or temp.date < closest_future.date:
                            closest_future = temp
                
                if closest_future:
                    return closest_future.market_temperature
            
            if closest_past:
                return closest_past.market_temperature
            
            # 데이터가 전혀 없으면 50 반환
            return 50
        except Exception as e:
            # 에러 발생 시 50 반환
            return 50


class PortfolioSerializer(serializers.ModelSerializer):
    stock_name = serializers.CharField(source='stock.stock_name', read_only=True)
    stock_id = serializers.CharField(source='stock.stock_id', read_only=True)
    current_price = serializers.SerializerMethodField()
    sentiment_score = serializers.SerializerMethodField()
    sector = serializers.CharField(source='stock.industry.industry_name', read_only=True, default="기타")

    class Meta:
        model = Portfolio
        fields = ['id', 'stock', 'stock_id', 'stock_name', 'quantity', 'current_price', 'sector', 'sentiment_score',]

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
        
    def get_sentiment_score(self, obj):
        try:
            # 해당 종목(obj.stock)의 일별 감정 점수 중 가장 최신 것 조회
            latest_temp = obj.stock.daily_market_temperature.order_by('-date').first()
            if latest_temp:
                return latest_temp.market_temperature
            return 50 # 데이터 없으면 기본값 50 (중립)
        except Exception:
            return 50
        
class TossCommentSerializer(serializers.ModelSerializer):
    """토스 커뮤니티 댓글 시리얼라이저"""
    class Meta:
        model = TossComment
        fields = ['comment_id', 'comment', 'written_at', 'created_at']


class NewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = News
        fields = ['id', 'title', 'description', 'link', 'pub_date']