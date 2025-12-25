# backend/integrations/services/data_collection_service.py
from stocks.models import Stock
from integrations.youtube.models import IngestionRun, TossComment
from integrations.youtube.models import YoutubeVideo

from integrations.youtube.clients.youtube_client import YoutubeClient
from integrations.toss.crawler import TossCrawler
from integrations.utils import parse_relative_time  # [추가] 시간 파싱 함수 임포트
from django.utils import timezone
import time
import threading

# 전역 변수로 실행 상태 관리
_collection_thread = None
_collection_stop_flag = threading.Event()
_collection_run_id = None


class DataCollectionService:
    def __init__(self):
        self.youtube_client = YoutubeClient()

    def collect_all_stocks(self, stop_event=None):
        """
        주식 데이터 수집 메인 함수
        stop_event: threading.Event 객체로, 중단 신호를 받습니다.
        """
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
                # 중단 신호 확인
                if stop_event and stop_event.is_set():
                    print(f"⚠️ 사용자에 의해 중단 요청됨 (Run ID: {run_instance.run_id})")
                    run_instance.status = 'FAIL'
                    run_instance.save()
                    return
                
                print(f"--- [{stock.stock_name}] 수집 시작 ---")
                
                # [A] 유튜브 수집
                try:
                    f_cnt, s_cnt = self._collect_youtube(stock, run_instance)
                    global_fetched += f_cnt
                    global_saved += s_cnt
                except Exception as e:
                    print(f"  └ 유튜브 실패: {e}")
                    # 에러가 발생해도 계속 진행

                # [B] 토스 수집
                crawler = None
                try:
                    crawler = TossCrawler()
                    f_cnt, s_cnt = self._collect_toss(crawler, stock, run_instance)
                    global_fetched += f_cnt
                    global_saved += s_cnt
                except Exception as e:
                    print(f"  └ 토스 실패: {e}")
                    # 에러가 발생해도 계속 진행
                finally:
                    try:
                        if crawler: 
                            crawler.close()
                    except Exception as e:
                        print(f"  └ 크롤러 종료 실패: {e}")
                
                # 중단 신호 확인
                if stop_event and stop_event.is_set():
                    print(f"⚠️ 사용자에 의해 중단 요청됨 (Run ID: {run_instance.run_id})")
                    run_instance.status = 'FAIL'
                    run_instance.save()
                    return
                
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
            # 모든 예외를 잡아서 서버가 죽지 않도록 함
            print(f"❌ 오류로 중단됨: {e}")
            import traceback
            traceback.print_exc()
            try:
                run_instance.status = 'FAIL'
                run_instance.save()
            except Exception as save_error:
                print(f"⚠️ 상태 저장 실패: {save_error}")

    def _collect_youtube(self, stock, run_instance):
        try:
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
                except Exception as e:
                    # 개별 영상 저장 실패해도 계속 진행
                    print(f"    └ 영상 저장 실패: {e}")
                    continue
            
            return fetched, saved
        except Exception as e:
            # 전체 유튜브 수집 실패해도 계속 진행
            print(f"  └ 유튜브 수집 전체 실패: {e}")
            return 0, 0

    def _collect_toss(self, crawler, stock, run_instance):
        try:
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
        except Exception as e:
            # 전체 토스 수집 실패해도 계속 진행
            print(f"  └ 토스 수집 전체 실패: {e}")
            return 0, 0


# 전역 함수: 수집 시작
def start_collection():
    """수집을 시작하는 전역 함수"""
    global _collection_thread, _collection_stop_flag, _collection_run_id
    
    # 이미 실행 중이면 중단
    if _collection_thread and _collection_thread.is_alive():
        return False, "이미 수집이 실행 중입니다."
    
    # 중단 플래그 초기화
    _collection_stop_flag.clear()
    
    # 서비스 인스턴스 생성
    service = DataCollectionService()
    
    # 스레드 시작
    def run():
        try:
            service.collect_all_stocks(stop_event=_collection_stop_flag)
        except Exception as e:
            print(f"❌ 수집 스레드 오류: {e}")
            import traceback
            traceback.print_exc()
    
    _collection_thread = threading.Thread(target=run)
    _collection_thread.daemon = True
    _collection_thread.start()
    
    return True, "데이터 수집이 시작되었습니다."


# 전역 함수: 수집 중단
def stop_collection():
    """수집을 중단하는 전역 함수"""
    global _collection_thread, _collection_stop_flag
    
    if _collection_thread and _collection_thread.is_alive():
        _collection_stop_flag.set()
        return True, "수집 중단 요청이 전송되었습니다."
    else:
        return False, "실행 중인 수집이 없습니다."


# 전역 함수: 수집 상태 확인
def is_collection_running():
    """수집이 실행 중인지 확인"""
    global _collection_thread
    return _collection_thread and _collection_thread.is_alive()