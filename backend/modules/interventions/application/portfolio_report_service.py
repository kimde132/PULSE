from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date as date_type
from typing import Any, Dict, List, Optional, Tuple

from django.contrib.auth import get_user_model
from django.db.models import Prefetch
from django.utils import timezone

from modules.interventions.infra.openai_client import OpenAIClient

# ✅ 전제 모델/서비스 import (프로젝트 실제 경로에 맞게 조정)
from modules.sentiment.infra.repositories import get_or_create_daily_market_temperature, calc_delta_pct
from modules.sentiment.infra.models import DailyMarketTemperature
from modules.sentiment.infra.models import StockDailyMarketTemperature
from modules.holdings.infra.models import Portfolio


User = get_user_model()


from modules.shared.dto import HoldingDTO, RiskItemDTO
from modules.interventions.application.dto_builders import risk_item_to_dict, build_market_payload


class PortfolioReportService:
    """
    - holdings 로드
    - market summary 로드/생성
    - StockDailyMarketTemperature 일괄 조회
    - 위험 랭킹 계산
    - LLM JSON 리포트 생성(실패 시 fallback)
    """

    def __init__(self, openai_client: Optional[OpenAIClient] = None):
        self.openai = openai_client or OpenAIClient()

    def generate(self, user: User, target_date: date_type, lookback_days: int = 7, top_n: int = 3) -> Dict[str, Any]:
        # 1) holdings
        from modules.holdings.infra.repositories import load_user_holdings
        holdings = load_user_holdings(user=user)

        # holdings가 없으면 빠른 응답
        if not holdings:
            market_obj = get_or_create_daily_market_temperature(target_date)
            delta = calc_delta_pct(target_date)
            return {
                "date": target_date.isoformat(),
                "user": {"id": user.id, "username": getattr(user, "username", str(user.id))},
                "market": build_market_payload(market_obj, delta),
                "holdings": [],
                "risk_ranking": [],
                "llm_report": self._fallback_report_no_holdings(target_date, market_obj, delta),
            }

        # 2) market summary
        market_obj = get_or_create_daily_market_temperature(target_date)
        delta = calc_delta_pct(target_date)

        # 3) 일별 종목 온도 일괄 조회
        from modules.sentiment.infra.repositories import load_stock_daily_temperature_map
        
        stock_ids = [h.stock_id for h in holdings]
        daily_map = load_stock_daily_temperature_map(target_date=target_date, stock_ids=stock_ids)

        # 4) 위험 랭킹 계산 (정책: 해당 날짜 데이터 없는 종목은 risk_ranking에서 제외)
        from modules.interventions.domain.risk_calculator import build_risk_items, select_top_risk_items
        
        risk_items, missing_ids = build_risk_items(
            holdings=holdings,
            market_temperature=int(market_obj.market_temperature),
            daily_map=daily_map,
        )

        top_items = select_top_risk_items(risk_items, top_n)

        # 5) LLM 리포트 생성 (실패 시 fallback)
        llm_report = self._generate_llm_report(
            user=user,
            target_date=target_date,
            lookback_days=lookback_days,
            market_obj=market_obj,
            delta_pct=delta,
            holdings=holdings,
            top_risk_items=top_items,
            missing_stock_ids=missing_ids,
        )

        return {
            "date": target_date.isoformat(),
            "user": {"id": user.id, "username": getattr(user, "username", str(user.id))},
            "market": build_market_payload(market_obj, delta),
            "holdings": [h.__dict__ for h in holdings],
            "risk_ranking": [risk_item_to_dict(x) for x in top_items],
            "llm_report": llm_report,
        }

    # -----------------------------
    # Risk Calculation and Payload builders (moved to domain/risk_calculator.py and application/dto_builders.py)
    # -----------------------------

    # -----------------------------
    # LLM
    # -----------------------------
    def _generate_llm_report(
        self,
        user: User,
        target_date: date_type,
        lookback_days: int,
        market_obj: DailyMarketTemperature,
        delta_pct: float,
        holdings: List[HoldingDTO],
        top_risk_items: List[RiskItemDTO],
        missing_stock_ids: List[str],
    ) -> Dict[str, Any]:
        # 위험 종목이 없으면 fallback(데이터 없음/전부 누락 등)
        if not top_risk_items:
            return self._fallback_report_no_rank(
                target_date=target_date,
                market_obj=market_obj,
                delta_pct=delta_pct,
                missing_stock_ids=missing_stock_ids,
            )

        prompt = self._build_prompt(
            user=user,
            target_date=target_date,
            lookback_days=lookback_days,
            market_obj=market_obj,
            delta_pct=delta_pct,
            holdings=holdings,
            top_risk_items=top_risk_items,
            missing_stock_ids=missing_stock_ids,
        )

        result = self.openai.generate_json_report(prompt)
        if not result.ok or not result.data:
            return self._fallback_report_llm_failed(
                target_date=target_date,
                market_obj=market_obj,
                delta_pct=delta_pct,
                top_risk_items=top_risk_items,
                missing_stock_ids=missing_stock_ids,
                error=result.error,
            )

        # 최소 키 검증 (형식이 깨져도 서버에서 안전하게 보정)
        data = result.data
        return self._sanitize_llm_report(data, target_date, missing_stock_ids)

    def _build_prompt(
        self,
        user: User,
        target_date: date_type,
        lookback_days: int,
        market_obj: DailyMarketTemperature,
        delta_pct: float,
        holdings: List[HoldingDTO],
        top_risk_items: List[RiskItemDTO],
        missing_stock_ids: List[str],
    ) -> str:
        # 금지어(지시문) 강제
        banned = ["매도", "매수", "사라", "팔아라", "무조건"]

        # LLM이 참고할 핵심 근거 데이터만 압축해서 전달
        holdings_payload = [h.__dict__ for h in holdings]
        risk_payload = [risk_item_to_dict(x) for x in top_risk_items]

        market_payload = build_market_payload(market_obj, delta_pct)

        # JSON ONLY 스키마를 프롬프트에 명시
        schema = {
            "title": "string",
            "summary": "string",
            "warnings": ["string", "..."],
            "watch_actions": ["string", "..."],
            "one_line": "string",
            "disclaimer": "string"
        }

        # Responses API에선 response_format을 강제하지 않고(변동 가능성),
        # 프롬프트로 'JSON만 출력'을 강하게 요구 + 서버에서 json.loads로 검증.
        # (Responses API 사용 예시는 공식 문서 참고) :contentReference[oaicite:3]{index=3}
        return f"""
너는 금융 교육/리스크 관리 관점의 어시스턴트다.
이 서비스는 종목을 추천하지 않는다. 사용자의 포트폴리오에 '개입(리스크 경고/역추천)'한다.

[절대 규칙]
- 출력은 오직 JSON 한 덩어리만. 설명/마크다운/코드블록 금지.
- 직접 지시문 금지: {", ".join(banned)} 단어를 절대 쓰지 마라.
- 허용 표현 예: "신규 편입은 보류", "비중 과다 주의", "관찰 강화", "리스크 점검", "분산 필요"
- 반드시 아래 근거를 포함하라:
  (1) 보유 비중/수량
  (2) 시장 온도 및 delta_pct
  (3) 종목 온도 vs 시장 gap
  (4) bearish_prob (가능하면)
- 면책 1줄 포함: "본 리포트는 참고용이며 투자 판단의 책임은 사용자에게 있습니다."

[입력 데이터]
date: {target_date.isoformat()}
lookback_days: {lookback_days}
market: {market_payload}
holdings: {holdings_payload}
top_risk_ranking: {risk_payload}
missing_stock_ids: {missing_stock_ids}

[출력 JSON 스키마]
{schema}

[작성 가이드]
- summary: 2~4문장, '포트폴리오 보호' 중심, 시장 상황(온도/등락)과 보유 집중도를 연결.
- warnings: 리스크가 큰 항목 위주로 2~5개, 각 항목은 1문장.
- watch_actions: 사용자가 할 수 있는 '점검/관찰/분산' 위주의 행동 2~5개(지시문 금지).
- one_line: 한 줄 결론(이모지 1개 정도 허용)
- disclaimer: 정확히 1문장

지금 바로 출력해라.
""".strip()

    def _sanitize_llm_report(self, data: Dict[str, Any], target_date: date_type, missing_stock_ids: List[str]) -> Dict[str, Any]:
        # 키 누락/타입 깨짐 방지
        title = str(data.get("title") or "⚠️ 포트폴리오 보호 리포트")
        summary = str(data.get("summary") or "")
        warnings = data.get("warnings") if isinstance(data.get("warnings"), list) else []
        watch_actions = data.get("watch_actions") if isinstance(data.get("watch_actions"), list) else []
        one_line = str(data.get("one_line") or "")
        disclaimer = str(data.get("disclaimer") or "본 리포트는 참고용이며 투자 판단의 책임은 사용자에게 있습니다.")

        # 누락 종목이 있다면 경고에 보조적으로 추가(LLM이 빼먹는 경우 보정)
        if missing_stock_ids:
            warnings = list(warnings)
            warnings.append(f"일부 보유 종목은 해당 날짜 원천 데이터가 없어 랭킹에서 제외되었습니다({len(missing_stock_ids)}개).")

        return {
            "title": title,
            "summary": summary,
            "warnings": [str(x) for x in warnings][:6],
            "watch_actions": [str(x) for x in watch_actions][:6],
            "one_line": one_line,
            "disclaimer": disclaimer,
        }

    # -----------------------------
    # Fallback reports
    # -----------------------------
    def _fallback_report_no_holdings(self, target_date: date_type, market_obj: DailyMarketTemperature, delta_pct: float) -> Dict[str, Any]:
        return {
            "title": "ℹ️ 포트폴리오 리포트",
            "summary": f"{target_date.isoformat()} 기준 보유 종목이 없어 리포트를 생성할 수 없습니다. "
                       f"시장 온도는 {int(market_obj.market_temperature)}이며 변동률은 {float(delta_pct):.2f}% 입니다.",
            "warnings": ["보유 종목을 등록하면 '개입 리포트'를 생성할 수 있습니다."],
            "watch_actions": ["관심 종목을 포트폴리오에 추가한 뒤 다시 리포트를 생성해 보세요."],
            "one_line": "보유 종목이 있어야 개입이 가능합니다.",
            "disclaimer": "본 리포트는 참고용이며 투자 판단의 책임은 사용자에게 있습니다.",
        }

    def _fallback_report_no_rank(self, target_date: date_type, market_obj: DailyMarketTemperature, delta_pct: float, missing_stock_ids: List[str]) -> Dict[str, Any]:
        base = {
            "title": "⚠️ 포트폴리오 보호 리포트",
            "summary": f"{target_date.isoformat()} 기준, 위험도 산정에 필요한 종목 원천 데이터가 부족해 TOP 랭킹을 구성하지 못했습니다. "
                       f"시장 온도 {int(market_obj.market_temperature)}, 변동률 {float(delta_pct):.2f}%.",
            "warnings": [],
            "watch_actions": ["원천 데이터가 수집된 이후 다시 리포트를 생성해 주세요.", "보유 비중이 큰 종목부터 변동성 점검을 권장합니다."],
            "one_line": "데이터가 확보되면 더 정확한 개입이 가능합니다.",
            "disclaimer": "본 리포트는 참고용이며 투자 판단의 책임은 사용자에게 있습니다.",
        }
        if missing_stock_ids:
            base["warnings"].append(f"해당 날짜 종목 데이터 누락: {len(missing_stock_ids)}개")
        else:
            base["warnings"].append("해당 날짜 종목 데이터가 충분하지 않습니다.")
        return base

    def _fallback_report_llm_failed(
        self,
        target_date: date_type,
        market_obj: DailyMarketTemperature,
        delta_pct: float,
        top_risk_items: List[RiskItemDTO],
        missing_stock_ids: List[str],
        error: Optional[str],
    ) -> Dict[str, Any]:
        # 서버가 직접 작성하는 "안전한" 템플릿
        first = top_risk_items[0]
        warnings = [
            f"{first.stock_name}은(는) 시장 대비 온도 격차가 크거나 보유 비중이 높아 리스크 점검이 필요합니다(비중 {first.portfolio_weight_pct}%, gap {first.vs_market_gap}).",
            "단기 변동성 확대 가능성에 대비해 포트폴리오 노출도를 점검해 보세요.",
        ]
        if missing_stock_ids:
            warnings.append(f"일부 보유 종목은 해당 날짜 원천 데이터가 없어 랭킹에서 제외되었습니다({len(missing_stock_ids)}개).")

        if error:
            warnings.append("리포트 생성 모델 호출이 실패하여 기본 템플릿으로 대체되었습니다.")

        return {
            "title": "⚠️ 포트폴리오 보호 리포트",
            "summary": f"{target_date.isoformat()} 시장 온도는 {int(market_obj.market_temperature)}이며 변동률은 {float(delta_pct):.2f}% 입니다. "
                       f"보유 종목 중 위험 노출이 큰 항목을 중심으로 관찰/점검 관점의 개입 신호를 제공합니다.",
            "warnings": warnings,
            "watch_actions": [
                "신규 편입은 보류하고, 보유 비중이 큰 종목부터 변동성 노출을 점검해 보세요.",
                "시장 대비 과열 신호가 있는 종목은 관찰 빈도를 높이고, 분산 필요성을 검토해 보세요.",
            ],
            "one_line": "지금은 '확신'보다 '리스크 관리'에 초점을 맞출 구간입니다.",
            "disclaimer": "본 리포트는 참고용이며 투자 판단의 책임은 사용자에게 있습니다.",
        }
