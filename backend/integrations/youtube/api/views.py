from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from youtube.services.comment_collect_service import CommentService

@api_view(["GET"])
def get_youtube_comments(request, video_id: str):
    service = CommentService()

    try:
        result_data = service.collect_comments(video_id)
        return Response(result_data, status=status.HTTP_200_OK)
    except Exception as e:
        print(f"에러: {e}")
        return Response({"error": "에러 발생"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)