from django.db import models

# TODO: 중복 방지 -UniqueConstraint를 추가
class YoutubeComment(models.Model):
    video_id = models.CharField(max_length=100)  # 어떤 영상의 댓글인지
    author = models.CharField(max_length=100)    # 작성자
    text = models.TextField()                    # 댓글 내용
    published_at = models.DateTimeField()        # 작성 시간

    def __str__(self):
        return f"{self.author}: {self.text[:20]}"
