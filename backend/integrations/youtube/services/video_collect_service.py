from django.utils import timezone
from datetime import datetime

from stocks.models import Stock
from integrations.youtube.models import YoutubeVideo
from integrations.youtube.clients.youtube_client import YoutubeClient

class VideoCollectService:
    def __init__(self):
        self.client = YoutubeClient()

    def collect_videos_for_top_stocks(self, limit=90):
        # 1. 시가총액 상위 90개 종목 가져오기
        stocks = Stock.objects.all().order_by('-market_cap')[:limit]
        
        # 오늘 00:00:00 시간을 구해서 RFC 3339 포맷으로 변환 (API 요구사항)
        now = timezone.now()
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        published_after = start_of_day.isoformat() # 예: '2025-12-22T00:00:00+09:00'

        print(f"=== 영상 수집 시작: 총 {len(stocks)}개 종목, 기준시간: {published_after} ===")

        for stock in stocks:
            self._collect_by_stock(stock, published_after)

    def _collect_by_stock(self, stock, published_after):
        query = f"{stock.stock_name} 주가"
        
        print(f"🔍 [{stock.stock_name}] 검색 중...")

        search_response = self.client.search_videos(
            query=query, 
            published_after=published_after
        )
        
        items = search_response.get("items", [])
        if not items:
            print(f"   -> 검색 결과 없음")
            return

        # 2. 검색 결과에서 Video ID만 추출
        # (검색 결과에는 댓글 수가 없어서 ID만 뽑아서 다시 물어봐야 함)
        video_ids = [item["id"]["videoId"] for item in items]

        # 3. 영상 상세 정보(댓글 수 포함) 조회 (Cost: 1)
        stats_response = self.client.get_video_statistics(video_ids)
        
        # 4. DB 저장
        for video_item in stats_response.get("items", []):
            self._save_video(stock, video_item)

    def _save_video(self, stock, item):
        try:
            snippet = item["snippet"]
            statistics = item["statistics"]
            video_id = item["id"]

            # 날짜 파싱
            published_at = snippet["publishedAt"] # 문자열 그대로 줘도 Django가 알아서 처리하기도 함

            # 댓글 수 (없으면 0)
            comment_count = int(statistics.get("commentCount", 0))

            # update_or_create: 이미 있으면 정보 갱신, 없으면 생성
            video, created = YoutubeVideo.objects.update_or_create(
                video_id=video_id,
                defaults={
                    "stock": stock,
                    "title": snippet["title"],
                    "description": snippet.get("description", ""),
                    "published_at": published_at,
                    "comment_count": comment_count,
                }
            )
            
            action = "신규" if created else "갱신"
            print(f"   -> [{action}] {video.title[:20]}... (댓글: {comment_count})")

        except Exception as e:
            print(f"   -> 저장 실패 ({item.get('id')}): {e}")