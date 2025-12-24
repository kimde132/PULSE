# apps/news/infra/naver_news_client.py
from __future__ import annotations

import requests
from django.conf import settings


class NaverNewsClient:
    BASE_URL = "https://openapi.naver.com/v1/search/news.json"

    def search(self, query: str, *, display: int = 10, start: int = 1, sort: str = "date") -> dict:
        if not settings.NAVER_CLIENT_ID or not settings.NAVER_CLIENT_SECRET:
            raise RuntimeError("NAVER_CLIENT_ID / NAVER_CLIENT_SECRET is not set")

        headers = {
            "X-Naver-Client-Id": settings.NAVER_CLIENT_ID,
            "X-Naver-Client-Secret": settings.NAVER_CLIENT_SECRET,
        }
        params = {
            "query": query,
            "display": display,
            "start": start,
            "sort": sort,  # date | sim
        }

        r = requests.get(self.BASE_URL, headers=headers, params=params, timeout=5)
        r.raise_for_status()
        return r.json()
