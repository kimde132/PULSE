from django.conf import settings
from googleapiclient.discovery import build

class YoutubeClient:
    def __init__(self):
        self.api_key = settings.YOUTUBE_API_KEY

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
                maxResults=10           # 상위 10개만
            ).execute()
            
            return response
        except Exception as e:
            print(f"유튜브 검색 API 에러: {e}")
            return {}

    def get_comments(self, video_id):
        try:
            response = self.youtube.commentThreads().list(
                part="snippet",         # 댓글 내용과 작성자 정보가 포함된 'snippet' 요청
                videoId=video_id,       # 대상 영상 ID
                maxResults=100,           # 가져올 개수
                textFormat="plainText"  # HTML 태그 없는 순수 텍스트로 요청
            ).execute()                 # .execute()를 호출해야 실제 요청이 날아갑니다!
            
            return response
            
        except Exception as e:
            print(f"유튜브 API 에러 발생: {e}")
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