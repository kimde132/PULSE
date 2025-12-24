# apps/news/api/serializers.py
from rest_framework import serializers
from ..models import News

class NewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = News
        fields = ("id", "title", "description", "link", "pub_date")
