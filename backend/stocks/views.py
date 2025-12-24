from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from django.shortcuts import render

from rest_framework.views import APIView
from .models import Stock
from .serializers import StockHomeSerializer
from .models import StockDaily
from .serializers import StockDailyChartSerializer
from rest_framework import generics

from integrations.naver_news.services.news_service import NewsService

class StockHomeListView(APIView):
    def get(self, request):
        # 모든 주식 가져오기 (daily_data를 미리 가져와서 N+1 문제 방지)
        stocks = Stock.objects.prefetch_related('daily_data').all()
        
        # 시가총액 순으로 정렬 (모델 Meta에 이미 ordering이 있지만 명시적으로)
        stocks = stocks.order_by('-market_cap')
        
        serializer = StockHomeSerializer(stocks, many=True)
        return Response(serializer.data)
    
class StockChartDataView(generics.ListAPIView):
    serializer_class = StockDailyChartSerializer

    def get_queryset(self):
        stock_id = self.kwargs['stock_id']
        # 최신 날짜순으로 30개 가져온 뒤 -> 다시 날짜 오름차순(과거->현재)으로 정렬해야 차트가 제대로 그려짐
        # Django 쿼리셋은 슬라이싱 후 정렬 변경이 불가능하므로 리스트로 변환하거나 클라이언트에서 처리하지만,
        # 여기서는 간단히 최신 30개를 가져오는 로직만 작성
        return StockDaily.objects.filter(stock__stock_id=stock_id).order_by('-date')[:30]
    

@api_view(["GET"])
def stock_news(request, stock_id: int):
    """
    종목 id로 종목명을 가져온 뒤 네이버 뉴스 검색 결과를 반환
    GET /api/stocks/<stock_id>/news/?display=10&sort=date&persist=1
    """
    try:
        stock = Stock.objects.get(pk=stock_id)
    except Stock.DoesNotExist:
        return Response({"detail": "stock not found"}, status=status.HTTP_404_NOT_FOUND)

    keyword = getattr(stock, "stock_name", None)
    if not keyword:
        return Response({"detail": "stock name field not found"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    display = int(request.query_params.get("display") or 10)
    sort = (request.query_params.get("sort") or "date").strip()
    persist = (request.query_params.get("persist") or "1").strip().lower() in ("1", "true", "yes", "y")

    # 안전 제한
    display = max(1, min(display, 30))          # 화면/쿼터 감안해서 30으로 제한 추천
    sort = sort if sort in ("date", "sim") else "date"

    svc = NewsService()
    items = svc.search_by_keyword(
        keyword,
        display=display,
        sort=sort,
        persist=persist,
        cache_ttl_seconds=300,  # ✅ 5분 캐시
    )

    return Response(
        {
            "stock_id": stock_id,
            "keyword": keyword,
            "count": len(items),
            "items": items,
        }
    )