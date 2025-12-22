from django.db import models
from stocks.models import Stock

class YoutubeVideo(models.Model):
    stock = models.ForeignKey(
        Stock, 
        on_delete=models.CASCADE, 
        related_name='youtube_videos',
        verbose_name='관련 종목'
    )
    
    video_id = models.CharField(max_length=50, unique=True) # 영상 ID (중복 방지)
    title = models.CharField(max_length=255)                # 영상 제목
    description = models.TextField(blank=True)              # 영상 설명
    comment_count = models.BigIntegerField(
        default=0,
        verbose_name='댓글 수'
    )
    published_at = models.DateTimeField()                   # 영상 업로드 시간
    collected_at = models.DateTimeField(auto_now_add=True)  # 수집한 시간 (데이터 관리용)

    class Meta:
        db_table = 'youtube_videos'
        verbose_name = '유튜브 영상'
        verbose_name_plural = '유튜브 영상 목록'
        ordering = ['-published_at'] # 최신순 정렬

    def __str__(self):
        return f"[{self.stock.stock_name}] {self.title[:30]}"


class YoutubeComment(models.Model):
    video = models.ForeignKey(
        YoutubeVideo, 
        on_delete=models.CASCADE, 
        related_name='comments',
        verbose_name='대상 영상'
    )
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