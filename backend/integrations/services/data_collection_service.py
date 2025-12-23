# backend/integrations/services/data_collection_service.py
from stocks.models import Stock
from integrations.youtube.models import IngestionRun, TossComment, YoutubeVideo
from integrations.youtube.clients.youtube_client import YoutubeClient
from integrations.toss.crawler import TossCrawler
import time

class DataCollectionService:
    def __init__(self):
        self.youtube_client = YoutubeClient()

    def collect_all_stocks(self):
        stocks = Stock.objects.order_by('-market_cap')[:100]
        
        if not stocks.exists():
            print("저장된 종목 데이터가 없습니다. Stock 테이블을 먼저 채워주세요.")
            return

        run_instance = IngestionRun.objects.create(source_type='TOSS_AND_YOUTUBE')
        
        total_fetched = 0
        
        for stock in stocks:
            print(f"--- [{stock.stock_name}] 수집 시작 ---")
            
            # [A] 유튜브 수집 (API라 빠름)
            try:
                self._collect_youtube(stock, run_instance)
            except Exception as e:
                print(f"  └ 유튜브 수집 실패: {e}")

            # [B] 토스 수집 (브라우저를 매번 새로 켬 -> 충돌 방지)
            crawler = None
            try:
                crawler = TossCrawler() # 브라우저 켜기
                self._collect_toss(crawler, stock, run_instance)
                total_fetched += 1
            except Exception as e:
                print(f"  └ 토스 수집 실패: {e}")
            finally:
                if crawler:
                    crawler.close() # 브라우저 끄기 (꼭 닫아야 메모리 안 터짐)
            
            # 봇 탐지 방지를 위해 종목 간 약간의 휴식
            time.sleep(1) 

        run_instance.status = 'SUCCESS'
        run_instance.total_fetched = total_fetched
        run_instance.save()

    def _collect_youtube(self, stock, run_instance):
        # (이전 코드와 동일 - 생략)
        query = f"{stock.stock_name} 주가 전망"
        videos = self.youtube_client.search_videos(query)
        for item in videos:
            try:
                # 중복 체크
                video_url = f"https://www.youtube.com/watch?v={item['id']['videoId']}"
                if YoutubeVideo.objects.filter(url=video_url).exists():
                    continue
                    
                YoutubeVideo.objects.create(
                    stock=stock,
                    run=run_instance,
                    title=item['snippet']['title'],
                    url=video_url,
                    thumbnail=item['snippet']['thumbnails']['high']['url'],
                    published_at=item['snippet']['publishedAt'] # dateutil.parser 필요 시 추가
                )
            except:
                continue

    def _collect_toss(self, crawler, stock, run_instance):
        comments = crawler.crawl_comments(stock.stock_name)
        if not comments:
            print(f"  └ 수집된 댓글 없음")
            return

        count = 0
        for text in comments:
            # 내용 중복 체크 (선택)
            if not TossComment.objects.filter(stock=stock, comment=text).exists():
                TossComment.objects.create(
                    stock=stock,
                    run=run_instance,
                    comment=text
                )
                count += 1
        print(f"  └ 댓글 {count}개 저장 완료")