"""
Holdings HTTP views (Portfolio CRUD)
"""

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from modules.assets.infra.models import Stock
from modules.holdings.infra.models import Portfolio
from modules.holdings.http.serializers import PortfolioSerializer


# ---------------------------------------------------------
# Portfolio 목록 조회(GET) 및 추가(POST)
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
# Portfolio 수정(PUT) 및 삭제(DELETE)
# ---------------------------------------------------------
@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def portfolio_detail(request, pk):
    """
    PUT /api/holdings/portfolio/<id>/ : 수량 수정
    DELETE /api/holdings/portfolio/<id>/ : 삭제
    """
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
