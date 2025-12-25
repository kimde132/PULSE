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
        stock_id = self.kwargs['stock_id']
        return StockDaily.objects.filter(stock__stock_id=stock_id).order_by('-date')[:30]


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
            return Response({'message': '이미 관심 종목에 있습니다.'}, status=status.HTTP_200_OK)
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

    keyword = getattr(stock, "stock_name", None)
    if not keyword:
        return Response({"detail": "stock name field not found"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    display = int(request.query_params.get("display") or 10)
    sort = (request.query_params.get("sort") or "date").strip()
    persist = (request.query_params.get("persist") or "1").strip().lower() in ("1", "true", "yes", "y")

    display = max(1, min(display, 30))
    sort = sort if sort in ("date", "sim") else "date"

    svc = NewsService()
    items = svc.search_by_keyword(
        keyword,
        display=display,
        sort=sort,
        persist=persist,
        cache_ttl_seconds=300,
    )

    return Response(
        {
            "stock_id": stock_id,
            "keyword": keyword,
            "count": len(items),
            "items": items,
        }
    )