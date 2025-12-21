from rest_framework import serializers

class YoutubeCommentCollectQuerySerializer(serializers.Serializer):
    max_results = serializers.IntegerField(required=False, min_value=1, max_value=100, default=5)

class YoutubeCommentSerializer(serializers.Serializer):
    author = serializers.CharField()
    text = serializers.CharField()
    published_at = serializers.DateTimeField()
