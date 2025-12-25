# backend/integrations/views.py
from django.http import JsonResponse
from integrations.services.data_collection_service import DataCollectionService
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .youtube.models import YoutubeVideo, IngestionRun
from .youtube.serializers import YoutubeVideoSerializer
from .serializers import IngestionRunSerializer

def start_crawling(request):
    """
    URL로 접속하면 크롤링 서비스를 실행하는 뷰
    """
    try:
        # 서비스 인스턴스 생성 및 실행
        service = DataCollectionService()
        service.collect_all_stocks()
        
        return JsonResponse({
            'status': 'success', 
            'message': '상위 100개 종목 수집이 완료되었습니다.'
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error', 
            'message': str(e)
        }, status=500)


class IngestionRunListView(generics.ListAPIView):
    """
    실행단위(IngestionRun) 목록 조회 API
    """
    queryset = IngestionRun.objects.all().order_by('-collected_at')
    serializer_class = IngestionRunSerializer


class IngestionRunDetailView(generics.RetrieveAPIView):
    """
    실행단위(IngestionRun) 상세 조회 API
    """
    queryset = IngestionRun.objects.all()
    serializer_class = IngestionRunSerializer
    lookup_field = 'run_id'