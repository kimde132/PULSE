"""
Interventions HTTP views (Report API)
External API uses "report" terminology, internal code uses "interventions"
"""

from __future__ import annotations

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

from modules.interventions.application.portfolio_report_service import PortfolioReportService
from modules.interventions.http.serializers import PortfolioReportRequestSerializer


class PortfolioReportView(APIView):
    """
    POST /api/report/
    로그인 사용자 기준 포트폴리오 개입 리포트 생성
    External API endpoint: /api/report/
    Internal usecase: GenerateInterventionReportUseCase (to be created in STEP 3)
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PortfolioReportRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)

        target_date = serializer.validated_data["date"]
        lookback_days = serializer.validated_data["lookback_days"]
        top_n = serializer.validated_data["top_n"]

        service = PortfolioReportService()
        payload = service.generate(
            user=request.user,
            target_date=target_date,
            lookback_days=lookback_days,
            top_n=top_n,
        )
        return Response(payload, status=status.HTTP_200_OK)
