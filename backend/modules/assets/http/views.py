from django.shortcuts import render, get_object_or_404
from django.db.models import Q

# Rest Framework
from rest_framework.views import APIView
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

# 모델
from modules.assets.infra.models import Stock, StockDaily
from modules.accounts.infra.models import Watchlist
# Note: Portfolio model is in modules.holdings.infra.models (used in holdings module)

# 시리얼라이저
from modules.assets.http.serializers import (
    StockHomeSerializer,
    StockDailyChartSerializer,
    StockSerializer,
)
# Note: PortfolioSerializer는 modules.holdings.http.serializers에 있음

# 외부 서비스
from modules.media.application.news_service import NewsService


# ---------------------------------------------------------
# 1. 메인 페이지
# ---------------------------------------------------------
class StockHomeListView(APIView):
    def get(self, request):
        stocks = Stock.objects.order_by('-market_cap').prefetch_related('daily_data')[:50]
        serializer = StockHomeSerializer(stocks, many=True)
        return Response(serializer.data)


# ---------------------------------------------------------
# 2. 차트 데이터
# ---------------------------------------------------------
class StockChartDataView(generics.ListAPIView):
    serializer_class = StockDailyChartSerializer

    def get_queryset(self):
        # urls.py에서 <str:stock_id> 로 넘겨준다고 가정
        stock_id = self.kwargs['stock_id']
        
        # [수정] 차트는 '과거 -> 현재' 순서로 그려야 하므로 
        # 최신 30개를 가져온 뒤, 다시 날짜 오름차순으로 정렬하거나 
        # 프론트엔드에서 뒤집어야 합니다. 여기서는 데이터를 가져와서 Python에서 뒤집습니다.
        queryset = StockDaily.objects.filter(stock__stock_id=stock_id).order_by('-date')[:30]
        
        # 쿼리셋 자체를 반환해야 ListAPIView가 작동하므로, 
        # 만약 순서를 뒤집으려면 리스트 슬라이싱 [::-1] 대신 reversed()를 쓰거나
        # 프론트엔드 처리에 맡기는 게 낫습니다. 
        # (일반적으로 DB 정렬은 비용이 드니 여기선 그대로 둡니다. 프론트에서 .reverse() 하세요)
        return queryset


# ---------------------------------------------------------
# 3. 검색 API
# ---------------------------------------------------------
@api_view(['GET'])
def stock_search(request):
    query = request.GET.get('q', '')
    if not query:
        return Response([])

    stocks = Stock.objects.filter(
        Q(stock_name__icontains=query) | Q(stock_id__icontains=query)
    )[:10]
    
    serializer = StockSerializer(stocks, many=True)
    return Response(serializer.data)


# ---------------------------------------------------------
# Note: Portfolio CRUD functions moved to modules/holdings/http/views.py
# ---------------------------------------------------------


# ---------------------------------------------------------
# 5. 관심 종목 추가
# ---------------------------------------------------------
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_watchlist(request):
    user = request.user
    stock_id = request.data.get('stock_id')

    try:
        stock = Stock.objects.get(stock_id=stock_id)
        watchlist_item, created = Watchlist.objects.get_or_create(
            user=user, 
            stock=stock
        )
        if not created:
            # [UX 개선] 이미 있으면 삭제(토글)하는 기능을 넣기도 합니다. 여기선 메시지만 반환.
            return Response({'message': '이미 관심 종목에 등록되어 있습니다.'}, status=status.HTTP_200_OK)
        return Response({'message': f'{stock.stock_name} 관심 등록 완료!'}, status=status.HTTP_201_CREATED)
    except Stock.DoesNotExist:
        return Response({'error': '존재하지 않는 종목코드입니다.'}, status=status.HTTP_404_NOT_FOUND)


# ---------------------------------------------------------
# 6. 뉴스 API
# ---------------------------------------------------------
@api_view(["GET"])
def stock_news(request, stock_id: str):
    try:
        stock = Stock.objects.get(stock_id=stock_id)
    except Stock.DoesNotExist:
        return Response({"detail": "stock not found"}, status=status.HTTP_404_NOT_FOUND)

    # [수정] getattr 대신 직접 접근이 더 명확합니다.
    keyword = stock.stock_name
    if not keyword:
        return Response({"detail": "stock name not found"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # 파라미터 처리
    try:
        display = int(request.query_params.get("display") or 10)
        display = max(1, min(display, 30))  # 1~30 제한
    except ValueError:
        display = 10
        
    sort = (request.query_params.get("sort") or "date").strip()
    sort = sort if sort in ("date", "sim") else "date"
    
    persist_param = (request.query_params.get("persist") or "1").strip().lower()
    persist = persist_param in ("1", "true", "yes", "y")

    # 서비스 호출
    svc = NewsService()
    
    # [수정] cache_ttl_seconds 인자 제거 (NewsService 정의에 따라 다름)
    # 만약 NewsService에 해당 인자가 없다면 에러가 발생합니다.
    # stock을 전달하여 뉴스를 해당 종목과 연결
    items = svc.search_by_keyword(
        keyword,
        display=display,
        sort=sort,
        persist=persist,
        stock=stock,  # 종목과 뉴스 연결
    )

    return Response(
        {
            "stock_id": stock_id,
            "keyword": keyword,
            "count": len(items),
            "items": items,
        }
    )