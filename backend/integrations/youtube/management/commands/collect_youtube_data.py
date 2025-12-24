from django.core.management.base import BaseCommand
from integrations.youtube.services.video_collect_service import VideoCollectService
from integrations.youtube.services.comment_collect_service import CommentCollectService
import time

class Command(BaseCommand):
    help = '시가총액 상위 종목의 유튜브 영상과 댓글을 자동으로 수집합니다.'

    def add_arguments(self, parser):
        # 실행할 때 --limit 50 처럼 숫자를 지정할 수 있게 옵션 추가 (기본값 90)
        parser.add_argument(
            '--limit', 
            type=int, 
            default=90, 
            help='수집할 상위 종목의 개수 (API 1일 할당량 고려하여 최대 95 추천)'
        )

    def handle(self, *args, **options):
        limit = options['limit']
        
        self.stdout.write(self.style.SUCCESS(f"🚀 유튜브 데이터 수집 파이프라인 시작 (대상: 상위 {limit}개 종목)"))
        start_time = time.time()

        # --------------------------------------------------------
        # 1단계: 영상 수집 (VideoCollectService)
        # --------------------------------------------------------
        self.stdout.write(self.style.WARNING(f"\n[Step 1] 종목별 영상 검색 및 정보 수집 시작..."))
        try:
            video_service = VideoCollectService()
            # limit만큼 상위 종목을 가져와서 '키워드 검색(전망)' + '댓글 많은순 정렬' 수행
            video_service.collect_videos_for_top_stocks(limit=limit)
            self.stdout.write(self.style.SUCCESS("✅ [Step 1] 영상 수집 완료"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ [Step 1] 영상 수집 중 오류 발생: {str(e)}"))
            return

        # --------------------------------------------------------
        # 2단계: 댓글 수집 (CommentCollectService)
        # --------------------------------------------------------
        self.stdout.write(self.style.WARNING(f"\n[Step 2] 수집된 영상들의 최신 댓글 수집 시작..."))
        try:
            comment_service = CommentCollectService()
            # 수집된 영상들 중 '최근 영상'을 조회해 '오늘 작성된 댓글'만 저장
            comment_service.collect_todays_comments()
            self.stdout.write(self.style.SUCCESS("✅ [Step 2] 댓글 수집 완료"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ [Step 2] 댓글 수집 중 오류 발생: {str(e)}"))
            return

        # --------------------------------------------------------
        # 완료
        # --------------------------------------------------------
        end_time = time.time()
        elapsed_time = end_time - start_time
        self.stdout.write(self.style.SUCCESS(f"\n✨ 모든 작업이 완료되었습니다! (소요시간: {elapsed_time:.2f}초)"))