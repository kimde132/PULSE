"""
Interventions HTTP serializers (Report API)
"""

from __future__ import annotations

from datetime import date as date_type
from django.utils import timezone
from rest_framework import serializers


class PortfolioReportRequestSerializer(serializers.Serializer):
    """
    POST /api/report/
    body(optional):
      - date: "YYYY-MM-DD" (없으면 timezone.localdate())
      - lookback_days: int (기본 7)
      - top_n: int (기본 3)
    """
    date = serializers.DateField(required=False)
    lookback_days = serializers.IntegerField(required=False, min_value=1, max_value=365)
    top_n = serializers.IntegerField(required=False, min_value=1, max_value=20)

    def validate(self, attrs):
        # date 기본값
        if "date" not in attrs:
            attrs["date"] = timezone.localdate()

        # lookback_days 기본값
        if "lookback_days" not in attrs:
            attrs["lookback_days"] = 7

        # top_n 기본값
        if "top_n" not in attrs:
            attrs["top_n"] = 3

        # DateField가 이미 "YYYY-MM-DD" 형식이 아니면 400으로 떨어뜨림.
        # (DRF DateField가 포맷 파싱 실패 시 자동으로 ValidationError 발생)
        d: date_type = attrs["date"]
        if not isinstance(d, date_type):
            raise serializers.ValidationError({"date": "Invalid date."})

        return attrs
