# backend/integrations/views.py
from django.http import JsonResponse
from integrations.services.data_collection_service import DataCollectionService
from rest_framework import generics
from .youtube.models import YoutubeVideo
from .youtube.serializers import YoutubeVideoSerializer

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