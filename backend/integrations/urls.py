from django.urls import path
from . import views

app_name = 'integrations'

urlpatterns = [
    # http://127.0.0.1:8000/integrations/crawl/ 주소로 접속하면 실행됨
    path('crawl/', views.start_crawling, name='start_crawling'),
    # 실행단위 관리 API
    path('api/runs/', views.IngestionRunListView.as_view(), name='ingestion_run_list'),
    path('api/runs/<int:run_id>/', views.IngestionRunDetailView.as_view(), name='ingestion_run_detail'),
    # 배치파일 실행/중단 API (토글)
    path('api/trigger-crawling/', views.trigger_crawling, name='trigger_crawling'),
    # 수집 상태 확인 API
    path('api/collection-status/', views.collection_status, name='collection_status'),
    # 수집 통계 API
    path('api/stats/', views.collection_stats, name='collection_stats'),
]