from django.shortcuts import render, get_object_or_404
from django.db.models import Q  # 검색 기능(OR 조건)을 위해 필수

# Rest Framework 관련
from rest_framework.views import APIView
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

# 모델 임포트
from .models import Stock, StockDaily
from accounts.models import Portfolio, Watchlist  # 포트폴리오 저장을 위해 필요

# 시리얼라이저 임포트 (여기가 핵심! StockSerializer가 꼭 있어야 함)
from .serializers import (
    StockHomeSerializer,
    StockDailyChartSerializer,
    StockSerializer,  # <--- [중요] 검색 결과 반환용
)

# 외부 서비스 (네이버 뉴스)
from integrations.naver_news.services.news_service import NewsService


# ---------------------------------------------------------
# 1. 메인 페이지 (시가총액 상위 50개)
# ---------------------------------------------------------
class StockHomeListView(APIView):
    def get(self, request):
        # N+1 문제 방지를 위해 prefetch_related 사용
        stocks = Stock.objects.order_by('-market_cap').prefetch_related('daily_data')[:50]
        serializer = StockHomeSerializer(stocks, many=True)
        return Response(serializer.data)


# ---------------------------------------------------------
# 2. 차트 데이터 (일별 주가)
# ---------------------------------------------------------
class StockChartDataView(generics.ListAPIView):
    serializer_class = StockDailyChartSerializer

    def get_queryset(self):
        stock_id = self.kwargs['stock_id']
        # 최신 30개 데이터 반환 (프론트에서 역순 정렬 필요할 수 있음)
        return StockDaily.objects.filter(stock__stock_id=stock_id).order_by('-date')[:30]


# ---------------------------------------------------------
# 3. [검색] 실시간 종목 검색 API (입력값 -> 리스트 반환)
# ---------------------------------------------------------
@api_view(['GET'])
def stock_search(request):
    """
    GET /api/stocks/search/?q=삼성
    """
    query = request.GET.get('q', '')
    if not query:
        return Response([])

    # 종목명이나 종목코드에 검색어가 포함된 것 찾기 (최대 10개)
    stocks = Stock.objects.filter(
        Q(stock_name__icontains=query) | Q(stock_id__icontains=query)
    )[:10]
    
    # 여기서 StockSerializer가 필요합니다. (없으면 500 에러 발생)
    serializer = StockSerializer(stocks, many=True)
    return Response(serializer.data)


# ---------------------------------------------------------
# 4. [등록] 보유 종목(Portfolio) 추가 API
# ---------------------------------------------------------
@api_view(['POST'])
@permission_classes([IsAuthenticated])  # 로그인한 사용자만 가능
def add_portfolio(request):
    """
    POST /api/stocks/portfolio/
    Body: { "stock_id": "005930", "quantity": 10 }
    """
    user = request.user
    stock_id = request.data.get('stock_id')
    quantity = request.data.get('quantity', 1)

    try:
        # stock_id 문자열로 종목 찾기
        stock = Stock.objects.get(stock_id=stock_id)
        
        # 없으면 생성, 있으면 가져오기 (get_or_create)
        # created가 True면 신규 생성, False면 이미 존재
        portfolio_item, created = Portfolio.objects.get_or_create(
            user=user, 
            stock=stock,
            defaults={'quantity': quantity}
        )
        
        if not created:
            # 이미 존재하면 수량을 업데이트하거나, 에러 메시지 반환
            # 여기서는 편의상 수량을 덮어쓰는 로직으로 예시
            portfolio_item.quantity = quantity
            portfolio_item.save()
            return Response({'message': '보유 수량이 업데이트되었습니다.'}, status=status.HTTP_200_OK)

        return Response({'message': f'{stock.stock_name} 추가 완료!'}, status=status.HTTP_201_CREATED)

    except Stock.DoesNotExist:
        return Response({'error': '존재하지 않는 종목코드입니다.'}, status=status.HTTP_404_NOT_FOUND)


# ---------------------------------------------------------
# 5. [등록] 관심 종목(Watchlist) 추가 API
# ---------------------------------------------------------
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_watchlist(request):
    """
    POST /api/stocks/watchlist/
    Body: { "stock_id": "005930" }
    """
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
# 6. [뉴스] 네이버 뉴스 통합 API
# ---------------------------------------------------------
@api_view(["GET"])
def stock_news(request, stock_id: str): # stock_id 타입을 str로 변경 권장 (종목코드는 보통 문자열)
    """
    종목 코드로 종목명을 가져온 뒤 네이버 뉴스 검색 결과를 반환
    GET /api/stocks/<stock_id>/news/?display=10&sort=date&persist=1
    """
    try:
        # pk 대신 stock_id 필드로 조회하는 것이 안전합니다.
        stock = Stock.objects.get(stock_id=stock_id)
    except Stock.DoesNotExist:
        return Response({"detail": "stock not found"}, status=status.HTTP_404_NOT_FOUND)

    keyword = getattr(stock, "stock_name", None)
    if not keyword:
        return Response({"detail": "stock name field not found"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    display = int(request.query_params.get("display") or 10)
    sort = (request.query_params.get("sort") or "date").strip()
    persist = (request.query_params.get("persist") or "1").strip().lower() in ("1", "true", "yes", "y")

    # 안전 제한
    display = max(1, min(display, 30))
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


# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from rest_framework import status

# from django.shortcuts import render

# from rest_framework.views import APIView
# from .models import Stock
# from .serializers import StockHomeSerializer
# from .models import StockDaily
# from .serializers import StockDailyChartSerializer
# from rest_framework import generics

# from integrations.naver_news.services.news_service import NewsService

# class StockHomeListView(APIView):
#     def get(self, request):
#         stocks = Stock.objects.order_by('-market_cap').prefetch_related('daily_data')[:50]
        
#         # 시가총액 순으로 정렬 (모델 Meta에 이미 ordering이 있지만 명시적으로)
#         # stocks = stocks.order_by('-market_cap')
        
#         serializer = StockHomeSerializer(stocks, many=True)
#         return Response(serializer.data)
    
# class StockChartDataView(generics.ListAPIView):
#     serializer_class = StockDailyChartSerializer

#     def get_queryset(self):
#         stock_id = self.kwargs['stock_id']
#         # 최신 날짜순으로 30개 가져온 뒤 -> 다시 날짜 오름차순(과거->현재)으로 정렬해야 차트가 제대로 그려짐
#         # Django 쿼리셋은 슬라이싱 후 정렬 변경이 불가능하므로 리스트로 변환하거나 클라이언트에서 처리하지만,
#         # 여기서는 간단히 최신 30개를 가져오는 로직만 작성
#         return StockDaily.objects.filter(stock__stock_id=stock_id).order_by('-date')[:30]
    

# @api_view(["GET"])
# def stock_news(request, stock_id: int):
#     """
#     종목 id로 종목명을 가져온 뒤 네이버 뉴스 검색 결과를 반환
#     GET /api/stocks/<stock_id>/news/?display=10&sort=date&persist=1
#     """
#     try:
#         stock = Stock.objects.get(pk=stock_id)
#     except Stock.DoesNotExist:
#         return Response({"detail": "stock not found"}, status=status.HTTP_404_NOT_FOUND)

#     keyword = getattr(stock, "stock_name", None)
#     if not keyword:
#         return Response({"detail": "stock name field not found"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#     display = int(request.query_params.get("display") or 10)
#     sort = (request.query_params.get("sort") or "date").strip()
#     persist = (request.query_params.get("persist") or "1").strip().lower() in ("1", "true", "yes", "y")

#     # 안전 제한
#     display = max(1, min(display, 30))          # 화면/쿼터 감안해서 30으로 제한 추천
#     sort = sort if sort in ("date", "sim") else "date"

#     svc = NewsService()
#     items = svc.search_by_keyword(
#         keyword,
#         display=display,
#         sort=sort,
#         persist=persist,
#         cache_ttl_seconds=300,  # ✅ 5분 캐시
#     )

#     return Response(
#         {
#             "stock_id": stock_id,
#             "keyword": keyword,
#             "count": len(items),
#             "items": items,
#         }
#     )