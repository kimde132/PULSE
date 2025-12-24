from django.utils import timezone
from datetime import datetime

from stocks.models import Stock
from integrations.youtube.models import YoutubeVideo
from integrations.youtube.clients.youtube_client import YoutubeClient

class VideoCollectService:
    TARGET_CHANNELS = [
        "서울경제TV", "매일경제TV", "YTN", "딜사이트경제TV", "이투데이TV",
        "한국증권TV", "주식초등학교", "MTN 머니투데이방송", "한국경제TV",
        "연합뉴스경제TV", "깨비증권 마블TV", "이데일리TV",
        "삼프로TV_경제의신과함께", "슈카월드", "김작가 TV", "815머니톡",
        "SBS Biz", "한경 코리아마켓",
        "삼성증권 Samsung POP", "미래에셋 스마트머니", "키움증권 채널K"
    ]

    def __init__(self):
        self.client = YoutubeClient()

    def collect_videos_for_top_stocks(self, limit=90):
        # 1. 시가총액 상위 90개 종목 가져오기
        stocks = Stock.objects.all().order_by('-market_cap')[:limit]
        
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        
        one_month_ago = today_start - timezone.timedelta(days=30)
        published_after = one_month_ago.isoformat()

        print(f"=== 영상 수집 시작: 최근 1개월 ({published_after} 이후) 영상 검색 ===")

        for stock in stocks:
            self._collect_by_stock(stock, published_after)

    def _collect_by_stock(self, stock, published_after):
        query = f"{stock.stock_name} 전망"
        
        print(f"🔍 [{stock.stock_name}] 검색 중...")

        search_response = self.client.search_videos(
            query=query, 
            published_after=published_after
        )
        
        items = search_response.get("items", [])
        if not items:
            print(f"   -> 검색 결과 없음")
            return
        
        filtered_items = []
        for item in items:
            channel_title = item["snippet"]["channelTitle"]
            
            # 검색된 채널명이 우리 리스트에 포함되어 있는지 확인 (부분 일치 허용 추천)
            # 예: "YTN news" -> "YTN"이 포함되므로 통과
            is_trusted = any(target in channel_title for target in self.TARGET_CHANNELS)
            
            if is_trusted:
                filtered_items.append(item)
            else:
                # (로그가 너무 많으면 이 줄은 주석 처리)
                # print(f"   -> [Skip] 신뢰할 수 없는 채널: {channel_title}")
                pass
        
        if not filtered_items:
            print(f"   -> 🚨 조건에 맞는 뉴스/경제 채널 영상이 없습니다.")
            return

        # 2. Video ID 추출 (필터링된 영상들만)
        video_ids = [item["id"]["videoId"] for item in filtered_items]

        # 3. 상세 정보(댓글 수) 조회
        stats_response = self.client.get_video_statistics(video_ids)
        video_details = stats_response.get("items", [])
        
        # 4. 댓글 많은 순 정렬
        sorted_videos = sorted(
            video_details, 
            key=lambda x: int(x["statistics"].get("commentCount", 0)), 
            reverse=True 
        )

        # 상위 N개 저장
        top_videos = sorted_videos[:10]
        print(f"   -> ✅ '{stock.stock_name}' 관련 신뢰 채널 영상 {len(top_videos)}개 확보")

        for video_item in top_videos:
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