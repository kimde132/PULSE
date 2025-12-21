from django.utils.dateparse import parse_datetime

from youtube.models import YoutubeComment
from youtube.clients.youtube_client import YoutubeClient

class CommentService:
    def __init__(self):
        self.client = YoutubeClient()

    def collect_comments(self, video_id):
        response = self.client.get_comments(video_id)
        saved_comments_list = []    # 저장된 댓글 정보를 담아서 돌려줄 리스트
        items = response.get("items", [])

        for item in items:
            snippet = item["snippet"]["topLevelComment"]["snippet"]

            # 날짜 문자열을 파이썬 날짜 객체로 변환
            dt = parse_datetime(snippet["publishedAt"])
            
            if dt is None:
                continue

            comment, created = YoutubeComment.objects.update_or_create(
                video_id=video_id,
                author=snippet.get("authorDisplayName", "알수없음"),
                text=snippet.get("textDisplay", ""),
                published_at=dt,
            )

            saved_comments_list.append({
                "author": comment.author,
                "text": comment.text,
                "published_at": comment.published_at
            })

        return saved_comments_list