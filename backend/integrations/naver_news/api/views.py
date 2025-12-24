# apps/news/api/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from ..services.news_service import NewsService


@api_view(["GET"])
def search_news(request):
    q = (request.query_params.get("q") or "").strip()
    if not q:
        return Response({"detail": "q(query) is required"}, status=status.HTTP_400_BAD_REQUEST)

    display = int(request.query_params.get("display") or 10)
    start = int(request.query_params.get("start") or 1)
    sort = (request.query_params.get("sort") or "date").strip()
    persist = (request.query_params.get("persist") or "1").strip() in ("1", "true", "True", "yes", "Y")

    svc = NewsService()
    items = svc.search_by_keyword(
        q,
        display=max(1, min(display, 100)),
        start=max(1, start),
        sort=sort if sort in ("date", "sim") else "date",
        persist=persist,
    )

    # DB 저장 여부와 관계없이 같은 포맷으로 반환
    return Response(
        {
            "query": q,
            "count": len(items),
            "items": items,
        }
    )
