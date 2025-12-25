from __future__ import annotations

import os
import requests
from dotenv import load_dotenv

# .env 파일 로드 (현재 디렉토리 또는 상위 디렉토리에서 .env를 찾음)
load_dotenv()

class NaverNewsClient:
    BASE_URL = "https://openapi.naver.com/v1/search/news.json"

    def search(self, query: str, *, display: int = 10, start: int = 1, sort: str = "date") -> dict:
        # settings.py가 아니라 os.getenv로 직접 가져옵니다.
        client_id = os.getenv("NAVER_CLIENT_ID")
        client_secret = os.getenv("NAVER_CLIENT_SECRET")

        if not client_id or not client_secret:
            raise RuntimeError("NAVER_CLIENT_ID / NAVER_CLIENT_SECRET is not set in .env file")

        headers = {
            "X-Naver-Client-Id": client_id,
            "X-Naver-Client-Secret": client_secret,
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