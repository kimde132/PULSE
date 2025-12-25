from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

from django.conf import settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class OpenAIResult:
    ok: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    raw_text: Optional[str] = None


class OpenAIClient:
    """
    OpenAI Python SDK 래퍼.
    - 타임아웃/예외 처리
    - 모델 출력(JSON 문자열)을 파싱해서 dict로 반환
    - 실패 시 ok=False
    """

    def __init__(self):
        # openai 공식 SDK (v1+)
        # https://platform.openai.com/docs/libraries (Python 예시: OpenAI())
        # :contentReference[oaicite:0]{index=0}
        try:
            from openai import OpenAI  # type: ignore
        except Exception as e:
            raise RuntimeError(
                "openai SDK가 설치되어 있지 않습니다. `pip install openai` 필요"
            ) from e

        timeout_sec = getattr(settings, "OPENAI_TIMEOUT_SEC", 12)
        max_retries = getattr(settings, "OPENAI_MAX_RETRIES", 0)

        # SDK는 내부적으로 httpx를 사용하며, OpenAI(timeout=...) 형태로 타임아웃 지정 가능
        # (Quickstart / Libraries 문서 기반) :contentReference[oaicite:1]{index=1}
        self._client = OpenAI(timeout=timeout_sec, max_retries=max_retries)

        self._model = getattr(settings, "OPENAI_MODEL", "gpt-5.2")
        self._temperature = getattr(settings, "OPENAI_TEMPERATURE", 0.2)
        self._max_output_tokens = getattr(settings, "OPENAI_MAX_OUTPUT_TOKENS", 500)

    def generate_json_report(self, prompt: str) -> OpenAIResult:
        """
        prompt: system+user를 합쳐 만든 '단일 텍스트 프롬프트'
        반환: JSON dict (파싱 성공 시)
        """
        try:
            # Responses API 예시: client.responses.create(model=..., input="...") :contentReference[oaicite:2]{index=2}
            resp = self._client.responses.create(
                model=self._model,
                input=prompt,
                temperature=self._temperature,
                max_output_tokens=self._max_output_tokens,
            )
            text = getattr(resp, "output_text", None)
            if not text:
                # 응답 구조가 바뀌었거나 빈 경우
                return OpenAIResult(ok=False, error="Empty model output", raw_text=None)

            # JSON만 요구하므로 파싱
            try:
                data = json.loads(text)
                if not isinstance(data, dict):
                    return OpenAIResult(
                        ok=False,
                        error="Model output is not a JSON object",
                        raw_text=text,
                    )
                return OpenAIResult(ok=True, data=data, raw_text=text)
            except json.JSONDecodeError:
                return OpenAIResult(ok=False, error="JSON parse failed", raw_text=text)

        except Exception as e:
            logger.exception("OpenAI call failed: %s", e)
            return OpenAIResult(ok=False, error=str(e), raw_text=None)
