from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Stock
from .serializers import StockHomeSerializer
from .models import StockDaily
from .serializers import StockDailyChartSerializer
from rest_framework import generics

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