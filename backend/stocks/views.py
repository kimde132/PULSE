from django.shortcuts import render, get_object_or_404
from django.db.models import Q

# Rest Framework
from rest_framework.views import APIView
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

# 모델
from .models import Stock, StockDaily
from accounts.models import Portfolio, Watchlist

# 시리얼라이저 (PortfolioSerializer 추가 필요)
from .serializers import (
    StockHomeSerializer,
    StockDailyChartSerializer,
    StockSerializer,
    PortfolioSerializer, # <--- [필수] serializers.py에 이 시리얼라이저가 있어야 합니다!
)

# 외부 서비스
from integrations.naver_news.services.news_service import NewsService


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
# 4. [포트폴리오] 목록 조회(GET) 및 추가(POST)
# ---------------------------------------------------------
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def portfolio_list(request):
    """
    GET: 내 포트폴리오 목록 조회
    POST: 포트폴리오에 종목 추가
    """
    user = request.user

    # [GET] 조회
    if request.method == 'GET':
        portfolio = Portfolio.objects.filter(user=user)
        # PortfolioSerializer가 없으면 만들어야 합니다 (아래 설명 참고)
        serializer = PortfolioSerializer(portfolio, many=True)
        return Response(serializer.data)

    # [POST] 추가
    elif request.method == 'POST':
        stock_id = request.data.get('stock_id')
        quantity = request.data.get('quantity', 1)

        try:
            stock = Stock.objects.get(stock_id=stock_id)
            portfolio_item, created = Portfolio.objects.get_or_create(
                user=user, 
                stock=stock,
                defaults={'quantity': quantity}
            )
            
            if not created:
                # 이미 있으면 수량 덮어쓰기 (또는 더하기 로직으로 변경 가능)
                portfolio_item.quantity = quantity
                portfolio_item.save()
                return Response({'message': '보유 수량이 업데이트되었습니다.'}, status=status.HTTP_200_OK)

            return Response({'message': f'{stock.stock_name} 추가 완료!'}, status=status.HTTP_201_CREATED)

        except Stock.DoesNotExist:
            return Response({'error': '존재하지 않는 종목코드입니다.'}, status=status.HTTP_404_NOT_FOUND)


# ---------------------------------------------------------
# 4-2. [포트폴리오] 수정(PUT) 및 삭제(DELETE)
# ---------------------------------------------------------
@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def portfolio_detail(request, pk):
    """
    PUT /api/stocks/portfolio/<id>/ : 수량 수정
    DELETE /api/stocks/portfolio/<id>/ : 삭제
    """
    # 내 포트폴리오 중에서 pk(ID)가 일치하는 것 찾기
    item = get_object_or_404(Portfolio, pk=pk, user=request.user)

    if request.method == 'PUT':
        new_quantity = request.data.get('quantity')
        if new_quantity:
            item.quantity = new_quantity
            item.save()
            return Response({'message': '수정되었습니다.'})
        return Response({'error': '수량을 입력해주세요.'}, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        item.delete()
        return Response({'message': '삭제되었습니다.'}, status=status.HTTP_204_NO_CONTENT)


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