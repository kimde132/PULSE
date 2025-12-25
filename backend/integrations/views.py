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


@api_view(['POST'])
def trigger_crawling(request):
    """
    배치파일(크롤링) 실행/중단 API (토글 기능)
    """
    try:
        from integrations.services.data_collection_service import (
            start_collection, 
            stop_collection, 
            is_collection_running
        )
        
        # 현재 실행 중인지 확인
        if is_collection_running():
            # 실행 중이면 중단
            success, message = stop_collection()
            return Response({
                'success': success,
                'message': message,
                'is_running': False
            }, status=status.HTTP_200_OK)
        else:
            # 실행 중이 아니면 시작
            success, message = start_collection()
            return Response({
                'success': success,
                'message': message,
                'is_running': True
            }, status=status.HTTP_200_OK)
    except Exception as e:
        # 모든 예외를 잡아서 서버가 죽지 않도록 함
        import traceback
        traceback.print_exc()
        return Response({
            'success': False,
            'error': str(e),
            'is_running': False
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def collection_status(request):
    """
    수집 상태 확인 API
    """
    try:
        from integrations.services.data_collection_service import is_collection_running
        return Response({
            'is_running': is_collection_running()
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'is_running': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def collection_stats(request):
    """
    데이터 수집 통계 API
    """
    from integrations.youtube.models import YoutubeVideo
    from integrations.naver_news.models import News
    from stocks.models import StockDailyMarketTemperature
    from django.utils import timezone
    from datetime import timedelta
    
    yesterday = timezone.now() - timedelta(hours=24)
    
    stats = {
        'recent_runs': IngestionRun.objects.filter(collected_at__gte=yesterday).count(),
        'total_runs': IngestionRun.objects.all().count(),
        'recent_videos': YoutubeVideo.objects.filter(created_at__gte=yesterday).count(),
        'total_videos': YoutubeVideo.objects.all().count(),
        'recent_news': News.objects.filter(pub_date__gte=yesterday).count(),
        'total_news': News.objects.all().count(),
        'recent_sentiment': StockDailyMarketTemperature.objects.filter(created_at__gte=yesterday).count(),
        'total_sentiment': StockDailyMarketTemperature.objects.all().count(),
        'latest_run': None
    }
    
    # 최신 실행단위 정보
    latest_run = IngestionRun.objects.all().order_by('-collected_at').first()
    if latest_run:
        from .serializers import IngestionRunSerializer
        stats['latest_run'] = IngestionRunSerializer(latest_run).data
    
    return Response(stats, status=status.HTTP_200_OK)