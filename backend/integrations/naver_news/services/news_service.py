# apps/news/services/news_service.py
from __future__ import annotations

import html
import re
from email.utils import parsedate_to_datetime
from typing import Any

from django.db import transaction
from django.utils import timezone

from ..infra.naver_news_client import NaverNewsClient
from ..models import News

_TAG_RE = re.compile(r"<[^>]+>")

def _strip_tags(text: str) -> str:
    return _TAG_RE.sub("", text or "")

def _clean(text: str) -> str:
    # HTML 엔티티(&quot; 등) + <b>태그 제거
    return html.unescape(_strip_tags(text)).strip()

def _parse_pubdate(pubdate: str):
    # 예: "Thu, 25 Dec 2025 10:12:00 +0900"
    dt = parsedate_to_datetime(pubdate)
    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, timezone.get_current_timezone())
    return dt


class NewsService:
    def __init__(self, client: NaverNewsClient | None = None):
        self.client = client or NaverNewsClient()

    def search_by_keyword(
        self,
        keyword: str,
        *,
        display: int = 10,
        start: int = 1,
        sort: str = "date",
        persist: bool = True,
    ) -> list[dict[str, Any]]:
        payload = self.client.search(keyword, display=display, start=start, sort=sort)
        items = payload.get("items", []) or []

        normalized: list[dict[str, Any]] = []
        for it in items:
            title = _clean(it.get("title", ""))
            description = _clean(it.get("description", ""))
            link = (it.get("link") or "").strip()
            pub_date_raw = it.get("pubDate") or ""

            try:
                pub_date = _parse_pubdate(pub_date_raw)
            except Exception:
                pub_date = timezone.now()

            normalized.append(
                {
                    "title": title,
                    "description": description,
                    "link": link,
                    "pub_date": pub_date,
                }
            )

        if persist:
            self._upsert_by_title(normalized)

        return normalized

    @transaction.atomic
    def _upsert_by_title(self, items: list[dict[str, Any]]) -> None:
        # title unique 기반 upsert
        for it in items:
            if not it["title"]:
                continue
            News.objects.update_or_create(
                title=it["title"],
                defaults={
                    "description": it["description"],
                    "link": it["link"],
                    "pub_date": it["pub_date"],
                },
            )
