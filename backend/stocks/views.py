from django.shortcuts import render, get_object_or_404
from django.db.models import Q

# Rest Framework
from rest_framework.views import APIView
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

# 모델
from .models import Stock, StockDaily, StockDailyMarketTemperature
from accounts.models import Portfolio, Watchlist
from integrations.youtube.models import TossComment

# 시리얼라이저
from .serializers import (
    StockHomeSerializer,
    StockDailyChartSerializer,
    StockSerializer,
    PortfolioSerializer,
    TossCommentSerializer,
)

# 외부 서비스
from integrations.naver_news.services.news_service import NewsService


# ---------------------------------------------------------
# 1. 메인 페이지
# ---------------------------------------------------------
class StockHomeListView(APIView):
    def get(self, request):
        # [성능 참고] 데이터가 많아지면 prefetch_related 대신 
        # 최신 가격만 가져오는 별도 로직이 필요할 수 있습니다.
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
        
        # 오늘 날짜 기준으로 과거 데이터 가져오기
        from django.utils import timezone
        from django.db.models import Prefetch
        
        today = timezone.now().date()
        
        # 오늘 날짜 이하의 데이터를 최대 30개 가져오기
        queryset = StockDaily.objects.filter(
            stock__stock_id=stock_id,
            date__lte=today  # 오늘 날짜 이하
        ).select_related('stock').prefetch_related(
            Prefetch(
                'stock__daily_market_temperature',
                queryset=StockDailyMarketTemperature.objects.order_by('-date')
            )
        ).order_by('-date')[:30]
        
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
# 4. [포트폴리오] 목록 조회(GET) 및 추가(POST)
# ---------------------------------------------------------
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def portfolio_list(request):
    user = request.user

    # [GET] 조회
    if request.method == 'GET':
        portfolio = Portfolio.objects.filter(user=user)
        serializer = PortfolioSerializer(portfolio, many=True)
        return Response(serializer.data)

    # [POST] 추가
    elif request.method == 'POST':
        stock_id = request.data.get('stock_id')
        try:
            # 입력받은 수량 (기본값 1, 문자열일 경우 int 변환)
            quantity = int(request.data.get('quantity', 1))
            if quantity <= 0:
                return Response({'error': '수량은 1개 이상이어야 합니다.'}, status=status.HTTP_400_BAD_REQUEST)
        except ValueError:
            return Response({'error': '유효하지 않은 수량입니다.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            stock = Stock.objects.get(stock_id=stock_id)
            portfolio_item, created = Portfolio.objects.get_or_create(
                user=user, 
                stock=stock,
                defaults={'quantity': quantity}
            )
            
            if not created:
                # [수정] 이미 존재하면 '덮어쓰기'가 아니라 '추가'하는 것이 자연스럽습니다.
                # 만약 '수정'을 원한다면 PUT 메서드를 사용해야 합니다.
                portfolio_item.quantity += quantity 
                portfolio_item.save()
                return Response({'message': f'추가 매수 완료! (총 {portfolio_item.quantity}주)'}, status=status.HTTP_200_OK)

            return Response({'message': f'{stock.stock_name} 포트폴리오 추가 완료!'}, status=status.HTTP_201_CREATED)

        except Stock.DoesNotExist:
            return Response({'error': '존재하지 않는 종목코드입니다.'}, status=status.HTTP_404_NOT_FOUND)


# ---------------------------------------------------------
# 4-2. [포트폴리오] 수정(PUT) 및 삭제(DELETE)
# ---------------------------------------------------------
@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def portfolio_detail(request, pk):
    # 내 포트폴리오 중에서 pk(ID)가 일치하는 것 찾기
    item = get_object_or_404(Portfolio, pk=pk, user=request.user)

    if request.method == 'PUT':
        try:
            new_quantity = int(request.data.get('quantity'))
            if new_quantity <= 0:
                return Response({'error': '수량은 1개 이상이어야 합니다.'}, status=status.HTTP_400_BAD_REQUEST)
            
            item.quantity = new_quantity
            item.save()
            return Response({'message': '수량이 수정되었습니다.'})
        except (ValueError, TypeError):
            return Response({'error': '유효한 수량을 입력해주세요.'}, status=status.HTTP_400_BAD_REQUEST)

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
        display = max(1, min(display, 30)) # 1~30 제한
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
    items = svc.search_by_keyword(
        keyword,
        display=display,
        sort=sort,
        persist=persist,
    )

    return Response(
        {
            "stock_id": stock_id,
            "keyword": keyword,
            "count": len(items),
            "items": items,
        }
    )


# ---------------------------------------------------------
# 7. 커뮤니티 댓글 API
# ---------------------------------------------------------
@api_view(["GET"])
def stock_comments(request, stock_id: str):
    """
    종목별 토스 커뮤니티 댓글 조회 API
    """
    try:
        stock = Stock.objects.get(stock_id=stock_id)
    except Stock.DoesNotExist:
        return Response({"detail": "stock not found"}, status=status.HTTP_404_NOT_FOUND)

    # 파라미터 처리
    try:
        limit = int(request.query_params.get("limit") or 50)
        limit = max(1, min(limit, 100))  # 1~100 제한
    except ValueError:
        limit = 50

    # 최신순으로 댓글 가져오기
    comments = TossComment.objects.filter(stock=stock).order_by('-written_at', '-created_at')[:limit]
    
    serializer = TossCommentSerializer(comments, many=True)
    return Response({
        "stock_id": stock_id,
        "stock_name": stock.stock_name,
        "count": len(serializer.data),
        "comments": serializer.data,
    })