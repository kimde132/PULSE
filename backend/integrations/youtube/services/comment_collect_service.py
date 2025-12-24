from django.utils import timezone
from django.utils.dateparse import parse_datetime
from integrations.youtube.models import YoutubeVideo, YoutubeComment
from integrations.youtube.clients.youtube_client import YoutubeClient

class CommentCollectService:
    SPAM_KEYWORDS = [
        # 1. 링크 및 접속 유도
        "http", "https", "카톡", "오픈채팅", "오픈챗", "텔레그램", "프로필", "링크",
        # 2. 영업/광고 멘트
        "수익왕", "무료방", "상담", "가입", "문의", "010-", "수익률", "원금", "복구",
        "추천주", "급등주",
    ]

    def __init__(self):
        self.client = YoutubeClient()

    def collect_todays_comments(self):
        """
        [Main] 최근 한달간 수집된 영상들을 훑으면서 '오늘' 달린 댓글만 수집합니다.
        """
        now = timezone.now()
        one_month_ago = now - timezone.timedelta(days=30)
        
        # DB에서 영상 목록 가져오기
        target_videos = YoutubeVideo.objects.filter(published_at__gte=one_month_ago)
        print(f"=== [댓글 수집 시작] 대상 영상: {target_videos.count()}개 ===")

        for video in target_videos:
            self._collect_comments_for_video(video)

    def _collect_comments_for_video(self, video):
        # 2. API 호출: 최신순으로 댓글 100개 요청 (비용: 1 Unit)
        response = self.client.get_comments(video.video_id)
        items = response.get("items", [])
        
        if not items:
            return

        # 기준 시간: 오늘 00시 00분 00초
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        
        saved_count = 0
        
        for item in items:
            snippet = item["snippet"]["topLevelComment"]["snippet"]
            
            text_content = snippet.get("textDisplay", "")
            if len(text_content) < 10:
                continue

            is_spam = any(keyword in text_content for keyword in self.SPAM_KEYWORDS)
            
            if is_spam:
                print(f"   🚫 [스팸 차단] {text_content[:20]}...")
                continue

            # 댓글 작성 시간 파싱 (문자열 -> datetime 객체)
            comment_dt = parse_datetime(snippet["publishedAt"])
            
            if comment_dt is None:
                continue

            # [핵심 로직] 댓글 작성 시간이 "오늘 00시"보다 이전이면?
            if comment_dt < today_start:
                # 최신순 정렬이므로, 옛날 댓글이 나오기 시작하면 뒤에는 볼 필요 없음!
                # 과감하게 break로 탈출 (효율성 극대화)
                break
            
            # "오늘" 작성된 댓글이므로 저장 진행
            try:
                YoutubeComment.objects.update_or_create(
                    video=video,  # ForeignKey로 영상과 연결
                    author=snippet.get("authorDisplayName", "알수없음"),
                    text=snippet.get("textDisplay", ""),
                    published_at=comment_dt,
                )
                saved_count += 1
            except Exception as e:
                # 이모지 등으로 인한 DB 에러 방지용 로그
                print(f"   -> 댓글 저장 에러: {e}")

        # 오늘 달린 댓글이 하나라도 있을 때만 로그 출력
        if saved_count > 0:
            print(f"   -> 💬 [{video.title[:10]}...] 오늘 댓글 {saved_count}개 추가됨")