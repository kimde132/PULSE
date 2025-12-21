from dataclasses import dataclass
from typing import List, Dict

from django.utils.dateparse import parse_datetime

from youtube.api.models import YoutubeComment
from youtube.clients.youtube_client import YoutubeClient


@dataclass
class CollectedComment:
    author: str
    text: str
    published_at: object  # datetime


class YoutubeCommentCollectService:
    def __init__(self, client: YoutubeClient | None = None):
        self.client = client or YoutubeClient()

    def collect_and_store(self, video_id: str, max_results: int = 5) -> List[Dict]:
        response = self.client.fetch_comment_threads(video_id=video_id, max_results=max_results)

        comments_data: List[Dict] = []

        for item in response.get("items", []):
            snippet = item["snippet"]["topLevelComment"]["snippet"]

            published_at = parse_datetime(snippet["publishedAt"])
            # parse_datetime가 None을 반환하는 극단 케이스 방어
            if published_at is None:
                # fallback: 그냥 저장 안 하거나, now()로 대체 정책을 정해야 함
                # 여기서는 저장 스킵으로 처리
                continue

            comment = YoutubeComment.objects.create(
                video_id=video_id,
                # author=snippet["authorDisplayName"]
                author=snippet.get("authorDisplayName", ""),
                text=snippet.get("textDisplay", ""),
                published_at=published_at,
            )

            comments_data.append(
                {
                    "author": comment.author,
                    "text": comment.text,
                    "published_at": comment.published_at,
                }
            )

        return comments_data
