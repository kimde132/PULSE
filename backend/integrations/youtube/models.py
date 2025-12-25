from django.db import models
from stocks.models import Stock

class IngestionRun(models.Model):
    run_id = models.BigAutoField(primary_key=True)
    source_type = models.CharField(max_length=50, choices=[
        ('TOSS', 'Toss Community'),
        ('YOUTUBE', 'Youtube Video'),
        ('NAVER', 'Naver News'),
    ])
    collected_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='SUCCESS') # SUCCESS, FAIL, PARTIAL
    total_fetched = models.IntegerField(default=0)
    saved_count = models.IntegerField(default=0)
    filtered_count = models.IntegerField(default=0)

    class Meta:
        db_table = 'ingestion_run'
        ordering = ['-collected_at']
    
    def __str__(self):
        return f"Run #{self.run_id} - {self.get_source_type_display()} ({self.status})"

class TossComment(models.Model):
    comment_id = models.BigAutoField(primary_key=True)
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, db_column='stock_id', related_name='toss_comments')
    run = models.ForeignKey(IngestionRun, on_delete=models.CASCADE, db_column='run_id', null=True, blank=True)
    comment = models.TextField(verbose_name='댓글 내용')
    written_at = models.DateTimeField(verbose_name='작성 시각', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='수집 시각') 
    # 주의: 토스는 정확한 작성 시간을 주지 않고 "5분 전" 등으로 줘서, 보통 수집 시간을 기준으로 잡거나 별도 파싱이 필요합니다.

    class Meta:
        db_table = 'toss_comment'

class YoutubeVideo(models.Model):
    video_id = models.BigAutoField(primary_key=True) # DB 내부 PK
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, db_column='stock_id', related_name='youtube_videos')
    run = models.ForeignKey(IngestionRun, on_delete=models.CASCADE, db_column='run_id', null=True, blank=True)
    
    title = models.TextField()
    url = models.TextField()
    thumbnail = models.TextField(null=True, blank=True)
    published_at = models.DateTimeField() # 영상 업로드 시간
    # ERD에는 없지만 중복 수집 방지를 위해 유튜브 고유 ID 저장용 필드가 있으면 좋습니다.
    # ERD를 엄격히 따른다면 url에서 파싱해서 비교해야 합니다. 편의상 여기선 ERD 필드만 유지합니다.

    class Meta:
        db_table = 'youtube_video'