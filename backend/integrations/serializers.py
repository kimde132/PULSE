from rest_framework import serializers
from .youtube.models import IngestionRun


class IngestionRunSerializer(serializers.ModelSerializer):
    source_type_display = serializers.SerializerMethodField()
    status_display = serializers.SerializerMethodField()
    
    class Meta:
        model = IngestionRun
        fields = [
            'run_id',
            'source_type',
            'source_type_display',
            'collected_at',
            'status',
            'status_display',
            'total_fetched',
            'saved_count',
            'filtered_count',
        ]
        read_only_fields = ['run_id', 'collected_at']
    
    def get_source_type_display(self, obj):
        source_map = {
            'TOSS': '토스 커뮤니티',
            'YOUTUBE': '유튜브',
            'NAVER': '네이버 뉴스',
            'TOSS_AND_YOUTUBE': '토스 + 유튜브',
        }
        return source_map.get(obj.source_type, obj.source_type)
    
    def get_status_display(self, obj):
        if obj.status == 'SUCCESS':
            return '성공'
        else:
            return '실패'

