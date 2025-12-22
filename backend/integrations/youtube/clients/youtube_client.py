import os
from django.conf import settings
from googleapiclient.discovery import build
from dotenv import load_dotenv
from googleapiclient.errors import HttpError


load_dotenv()

class YoutubeClient:
    def __init__(self):
        # self.api_key = settings.YOUTUBE_API_KEY
        self.api_key = os.getenv("YOUTUBE_API_KEY")

        if not self.api_key:
            print("⚠️ 경고: .env 파일에서 API KEY를 찾을 수 없습니다!")

        self.youtube = build("youtube", "v3", developerKey=self.api_key)

    def search_videos(self, query, published_after):
        """
        query: 검색어 (예: "삼성전자 주가")
        published_after: 이 시간 이후 영상만 검색 (RFC 3339 포맷, 예: '2025-12-22T00:00:00Z')
        """
        try:
            response = self.youtube.search().list(
                part="snippet",
                q=query,                # 검색어
                type="video",           # 채널/재생목록 제외하고 '영상'만
                order="relevance",      # 관련성 순 (정확도)
                publishedAfter=published_after, # 이 시간 이후에 업로드된 것만
                videoDuration="medium", # 4분~20분 (쇼츠 제외하고 싶으면 medium, 다 원하면 파라미터 삭제)
                maxResults=50           # 상위 50개만
            ).execute()
            
            return response
        except Exception as e:
            print(f"유튜브 검색 API 에러: {e}")
            return {}

    def get_comments(self, video_id):
        try:
            response = self.youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=100,
                textFormat="plainText"
            ).execute()
            
            return response
            
        except HttpError as e:
            # 에러 내용을 문자열로 확인
            error_content = str(e)
            
            # [수정됨] "댓글 사용 중지(commentsDisabled)" 에러인 경우
            if "commentsDisabled" in error_content:
                print(f"   -> 🚫 댓글이 중지된 영상입니다. (ID: {video_id}) - 건너뜀")
                return {} # 빈 결과 반환해서 조용히 넘어가기
            
            # 그 외의 진짜 에러(쿼터 초과 등)는 출력
            print(f"⚠️ 유튜브 API 에러 발생: {e}")
            return {}
            
        except Exception as e:
            print(f"알 수 없는 에러 발생: {e}")
            return {}
        
    def get_video_statistics(self, video_ids: list):
        """
        영상 ID 리스트를 받아서 조회수, 댓글수 같은 통계 정보를 가져옵니다.
        video_ids: ['id1', 'id2', ...]
        """
        if not video_ids:
            return {}

        try:
            ids_string = ",".join(video_ids)
            
            response = self.youtube.videos().list(
                part="statistics,snippet", # 통계와 기본정보
                id=ids_string
            ).execute()
            
            return response
        except Exception as e:
            print(f"영상 상세정보 조회 실패: {e}")
            return {}