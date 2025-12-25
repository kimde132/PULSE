# backend/integrations/services/data_collection_service.py
from stocks.models import Stock
from integrations.youtube.models import IngestionRun, TossComment
from integrations.youtube.models import YoutubeVideo

from integrations.youtube.clients.youtube_client import YoutubeClient
from integrations.toss.crawler import TossCrawler
from integrations.utils import parse_relative_time  # [추가] 시간 파싱 함수 임포트
from django.utils import timezone
import time

class DataCollectionService:
    def __init__(self):
        self.youtube_client = YoutubeClient()

    def collect_all_stocks(self):
        # [설정] 테스트를 위해 1개로 제한 (나중에 50개 등으로 변경하세요)
        # stocks = Stock.objects.order_by('-market_cap')[:50]
        stocks = Stock.objects.order_by('-market_cap')[:50]
        
        if not stocks.exists():
            print("저장된 종목 데이터가 없습니다.")
            return

        # 1. 영수증(Run) 발행
        run_instance = IngestionRun.objects.create(source_type='TOSS_AND_YOUTUBE', status='RUNNING')
        print(f"🚀 크롤링 시작! (Run ID: {run_instance.run_id})")

        global_fetched = 0
        global_saved = 0
        
        try:
            for stock in stocks:
                print(f"--- [{stock.stock_name}] 수집 시작 ---")
                
                # [A] 유튜브 수집
                try:
                    f_cnt, s_cnt = self._collect_youtube(stock, run_instance)
                    global_fetched += f_cnt
                    global_saved += s_cnt
                except Exception as e:
                    print(f"  └ 유튜브 실패: {e}")

                # [B] 토스 수집
                crawler = None
                try:
                    crawler = TossCrawler()
                    f_cnt, s_cnt = self._collect_toss(crawler, stock, run_instance)
                    global_fetched += f_cnt
                    global_saved += s_cnt
                except Exception as e:
                    print(f"  └ 토스 실패: {e}")
                finally:
                    if crawler: crawler.close()
                
                time.sleep(1)

            # 2. 최종 결과 계산 및 영수증 마감
            global_filtered = global_fetched - global_saved  # 전체 - 저장 = 중복(필터링됨)

            run_instance.status = 'SUCCESS'
            run_instance.total_fetched = global_fetched
            run_instance.saved_count = global_saved
            run_instance.filtered_count = global_filtered
            run_instance.save()
            
            print(f"✅ 수집 완료 (Run ID: {run_instance.run_id})")
            print(f"   - 총 발견: {global_fetched}")
            print(f"   - 중복 제외 저장: {global_saved}")
            print(f"   - 중복 필터링: {global_filtered}")

        except Exception as e:
            run_instance.status = 'FAIL'
            run_instance.save()
            print(f"❌ 오류로 중단됨: {e}")

    def _collect_youtube(self, stock, run_instance):
        query = f"{stock.stock_name} 주가 전망"
        videos = self.youtube_client.search_videos(query)
        
        fetched = len(videos)
        saved = 0
        
        for item in videos:
            try:
                video_url = f"https://www.youtube.com/watch?v={item['id']['videoId']}"
                # 중복 체크
                if YoutubeVideo.objects.filter(url=video_url).exists():
                    continue 
                    
                YoutubeVideo.objects.create(
                    stock=stock,
                    run=run_instance,
                    title=item['snippet']['title'],
                    url=video_url,
                    thumbnail=item['snippet']['thumbnails']['high']['url'],
                    published_at=item['snippet']['publishedAt']
                )
                saved += 1
            except:
                continue
        
        return fetched, saved

    def _collect_toss(self, crawler, stock, run_instance):
        # 딕셔너리 리스트 반환: [{'text': '...', 'time_str': '...'}, ...]
        comments_data = crawler.crawl_comments(stock.stock_name, limit=50)
        
        fetched = len(comments_data)
        if not comments_data:
            print(f"  └ 수집된 댓글 없음")
            return 0, 0

        saved = 0
        for item in comments_data:
            try:
                text = item['text']
                time_str = item['time_str']

                # 1. [순서 변경] 먼저 시간 파싱을 수행합니다.
                written_dt = parse_relative_time(time_str)

                # 2. [순서 변경] 파싱된 시간이 있고, 타임존 정보가 없다면 붙여줍니다.
                if written_dt and timezone.is_naive(written_dt):
                    written_dt = timezone.make_aware(written_dt, timezone.get_current_timezone())
                
                # (옵션) 만약 파싱에 실패해서 written_dt가 None이면 현재 시간으로 넣거나 스킵
                if written_dt is None:
                    written_dt = timezone.now()

                # 중복 체크
                if not TossComment.objects.filter(stock=stock, comment=text).exists():
                    TossComment.objects.create(
                        stock=stock,
                        run=run_instance,
                        comment=text,
                        written_at=written_dt
                    )
                    saved += 1
            except Exception as e:
                # [디버깅] 에러 내용을 출력해야 원인을 알 수 있습니다!
                print(f"    └ 개별 댓글 저장 실패: {e}")
                continue
        
        print(f"  └ 댓글 발견 {fetched}개 / 신규 저장 {saved}개")
        return fetched, saved