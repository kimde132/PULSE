from django.urls import path
from . import views

app_name = 'integrations'

urlpatterns = [
    # http://127.0.0.1:8000/integrations/crawl/ 주소로 접속하면 실행됨
    path('crawl/', views.start_crawling, name='start_crawling'),
]