from django.conf import settings
from googleapiclient.discovery import build

class YoutubeClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.YOUTUBE_API_KEY
        self._client = build("youtube", "v3", developerKey=self.api_key)

    def fetch_comment_threads(self, video_id: str, max_results: int = 5) -> dict:
        return (
            self._client.commentThreads()
            .list(
                part="snippet",
                videoId=video_id,
                maxResults=max_results,
                textFormat="plainText",
            )
            .execute()
        )