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
        new_quantity = request.data.get('quantity')
        if new_quantity:
            item.quantity = new_quantity
            item.save()
            return Response({'message': '수정되었습니다.'})
        return Response({'error': '수량을 입력해주세요.'}, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        item.delete()
        return Response({'message': '삭제되었습니다.'}, status=status.HTTP_204_NO_CONTENT)
