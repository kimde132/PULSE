from django.db import models

class YoutubeComment(models.Model):
    video_id = models.CharField(max_length=100)           # 어떤 영상의 댓글인지
    author = models.CharField(max_length=100)             # 작성자
    text = models.TextField()                             # 댓글 내용
    published_at = models.DateTimeField()                 # 작성 시간
    created_at = models.DateTimeField(auto_now_add=True)  #DB 저장 시간

    class Meta:
        db_table = 'youtube_comments'         # DB 테이블 이름
        constraints = [
            models.UniqueConstraint(
                fields=['video_id', 'author', 'text', 'published_at'], # 영상ID + 작성자 + 내용 + 작성시간이 모두 같으면 저장하지 않음
                name='unique_comment'
            )
        ]

    def __str__(self):
        return f"[{self.video_id}] {self.author}: {self.text[:20]}"