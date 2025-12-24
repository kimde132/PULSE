from rest_framework import generics
from .models import YoutubeVideo
from .serializers import YoutubeVideoSerializer

class StockYoutubeListView(generics.ListAPIView):
    serializer_class = YoutubeVideoSerializer

    def get_queryset(self):
        stock_id = self.kwargs['stock_id']
        # 해당 종목의 영상을 최신순으로 가져옴
        return YoutubeVideo.objects.filter(stock_id=stock_id).order_by('-published_at')