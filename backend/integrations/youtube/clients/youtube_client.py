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

    def search_videos(self, query, max_results=50):
        try:
            search_response = self.youtube.search().list(
                q=query,
                part='snippet',
                maxResults=max_results,
                order='relevance',
                type='video'
            ).execute()
            
            return search_response.get('items', [])
        except Exception as e:
            print(f"YouTube API Error: {e}")
            return []