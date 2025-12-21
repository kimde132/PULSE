from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from youtube.api.serializers import (
    YoutubeCommentCollectQuerySerializer,
)
from youtube.services.comment_collect_service import YoutubeCommentCollectService


@api_view(["GET"])
def get_youtube_comments(request, video_id: str):
    qs = YoutubeCommentCollectQuerySerializer(data=request.query_params)
    qs.is_valid(raise_exception=True)

    max_results = qs.validated_data["max_results"]

    service = YoutubeCommentCollectService()

    try:
        data = service.collect_and_store(video_id=video_id, max_results=max_results)
        return Response(data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
