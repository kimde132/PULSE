from django.conf import settings
from googleapiclient.discovery import build

class YoutubeClient:
    def __init__(self):
        self.api_key = settings.YOUTUBE_API_KEY

        self.youtube = build("youtube", "v3", developerKey=self.api_key)

    def get_comments(self, video_id):
        try:
            response = self.youtube.commentThreads().list(
                part="snippet",         # 댓글 내용과 작성자 정보가 포함된 'snippet' 요청
                videoId=video_id,       # 대상 영상 ID
                maxResults=10,           # 가져올 개수
                textFormat="plainText"  # HTML 태그 없는 순수 텍스트로 요청
            ).execute()                 # .execute()를 호출해야 실제 요청이 날아갑니다!
            
            return response
            
        except Exception as e:
            print(f"유튜브 API 에러 발생: {e}")
            return {}