"""
포트폴리오 LLM 분석 서비스 - SSAFY GMS API 연동
"""
import os
import requests
import json
from typing import Dict, List, Optional
from django.conf import settings
from integrations.naver_news.services.news_service import NewsService


class PortfolioLLMService:
    """
    포트폴리오 데이터를 기반으로 SSAFY GMS LLM을 활용한 분석 및 조언을 제공하는 서비스
    """
    
    def __init__(self):
        self.api_url = settings.LLM_API_URL
        self.api_key = getattr(settings, 'LLM_API_KEY', None)
        self.model = getattr(settings, 'OPENAI_MODEL', 'gpt-4o-mini')  # GMS API가 OpenAI 모델명을 받을 경우
        self.news_service = NewsService()
        
        if not self.api_url:
            raise ValueError("LLM_API_URL이 설정되지 않았습니다.")
    
    def analyze_portfolio(self, portfolio_data: Dict) -> str:
        """
        포트폴리오 전체를 분석하여 인사이트를 제공
        
        Args:
            portfolio_data: 포트폴리오 데이터 (종목, 비중, 감정 점수 등)
        
        Returns:
            분석 결과 텍스트
        """
        holdings = portfolio_data.get('holdings', [])
        total_value = portfolio_data.get('total_value', 0)
        
        if not holdings:
            return "포트폴리오에 보유 종목이 없습니다. 종목을 추가하여 분석을 시작하세요."
        
        # 네이버 뉴스 제목 수집 (토큰 효율을 위해 각 종목당 최대 3개)
        news_context = self._collect_news_titles(holdings)
        
        # 포트폴리오 데이터를 효율적으로 구조화
        portfolio_summary = self._format_portfolio_data(holdings, total_value)
        
        # 프롬프트 생성
        system_prompt = """당신은 전문 투자 분석가입니다. 사용자의 포트폴리오 데이터, 감정 점수, 그리고 최신 뉴스 제목을 바탕으로 
실제 시장 흐름을 반영한 종합적인 분석과 투자 조언을 제공해야 합니다. 
구체적이고 실용적인 인사이트를 제공하되, 투자 결정은 사용자가 내리도록 안내하세요."""

        user_prompt = f"""다음은 사용자의 포트폴리오 정보입니다:

{portfolio_summary}

최신 뉴스 제목:
{news_context}

**중요**: 위 포트폴리오 데이터의 숫자(총 자산, 종목 수, 비중, 가격, 수량 등)는 실제 데이터입니다. 
분석 시 반드시 이 숫자들을 정확히 언급하고, 계산된 비중과 감정 점수를 기반으로 분석해주세요.

위 정보를 바탕으로 다음을 포함한 종합 분석을 제공해주세요:
1. 포트폴리오 구성 평가 (업종 분산도, 집중도) - 실제 비중 숫자를 언급
2. 감정 점수를 바탕으로 한 시장 여론 분석 - 각 종목의 실제 감정 점수 반영
3. 최신 뉴스 흐름을 반영한 시장 동향 분석
4. 리밸런싱 제안 (필요시) - 실제 비중을 고려한 구체적 제안
5. 구체적인 투자 조언 - 실제 보유 수량과 가격을 고려

한국어로 답변하고, 이모지를 적절히 사용하여 가독성을 높여주세요. 
반드시 실제 숫자 데이터를 정확히 언급하세요."""

        try:
            response = self._call_llm_api(system_prompt, user_prompt)
            return response.strip()
        
        except Exception as e:
            # API 오류 상세 정보
            error_msg = str(e)
            error_type = type(e).__name__
            
            # 에러 로그 출력 (서버 콘솔에서 확인 가능)
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"LLM API 호출 실패: {error_type} - {error_msg}")
            
            # "Invalid target domain" 에러인 경우 특별 처리
            if "Invalid target domain" in error_msg or "도메인 오류" in error_msg:
                # 규칙 기반 분석으로 대체 (로컬 개발 환경)
                return self._rule_based_analysis(holdings, total_value, news_context)
            
            # 사용자에게는 간단한 메시지와 함께 기본 분석 제공
            return f"⚠️ AI 분석을 사용하려면 LLM API가 정상 작동해야 합니다.\n\n에러: {error_msg}\n\n기본 분석을 제공합니다:\n{self._fallback_analysis(holdings, total_value)}"
    
    def analyze_stock(self, stock_data: Dict) -> str:
        """
        단일 종목을 분석하여 인사이트를 제공
        
        Args:
            stock_data: 종목 데이터 (종목명, 가격, 감정 점수, 뉴스, 댓글 등)
        
        Returns:
            분석 결과 텍스트
        """
        stock_name = stock_data.get('stock_name', '')
        price = stock_data.get('price', 0)
        change_pct = stock_data.get('change_pct', 0)
        sentiment_score = stock_data.get('sentiment_score', 50)
        volume = stock_data.get('volume', 0)
        news_titles = stock_data.get('news_titles', [])
        comments = stock_data.get('comments', [])
        
        # 뉴스 제목 수집
        news_context = ""
        if news_titles:
            news_context = "\n".join([f"- {title}" for title in news_titles[:5]])
        else:
            news_context = "최신 뉴스 정보가 없습니다."
        
        # 댓글 요약 (최대 5개)
        comments_summary = ""
        if comments:
            comments_text = "\n".join([f"- {c.get('comment', '')[:100]}..." if len(c.get('comment', '')) > 100 else f"- {c.get('comment', '')}" for c in comments[:5]])
            comments_summary = f"\n커뮤니티 댓글 샘플:\n{comments_text}"
        else:
            comments_summary = "\n커뮤니티 댓글이 없습니다."
        
        # 프롬프트 생성
        system_prompt = """당신은 전문 주식 분석가입니다. 사용자가 제공한 종목의 가격, 감정 점수, 뉴스, 커뮤니티 반응을 종합적으로 분석하여 
실용적이고 구체적인 투자 인사이트를 제공해야 합니다. 객관적이고 균형잡힌 분석을 제공하되, 투자 결정은 사용자가 내리도록 안내하세요."""

        user_prompt = f"""다음은 {stock_name} 종목의 정보입니다:

📊 기본 정보:
- 현재가: {price:,.0f}원
- 등락률: {change_pct:+.2f}%
- 거래량: {volume:,}주
- 감정 점수: {sentiment_score}/100 ({self._get_sentiment_label(sentiment_score)})

📰 최신 뉴스:
{news_context}
{comments_summary}

위 정보를 바탕으로 다음을 포함한 종합 분석을 제공해주세요:
1. 현재가 및 등락률 분석
2. 감정 점수를 바탕으로 한 시장 여론 평가
3. 뉴스와 커뮤니티 반응을 통한 시장 동향 분석
4. 투자 시 고려사항 및 리스크 요인
5. 단기/중기 전망 및 투자 조언

한국어로 답변하고, 이모지를 적절히 사용하여 가독성을 높여주세요. 객관적이고 균형잡힌 분석을 제공하세요."""

        try:
            response = self._call_llm_api(system_prompt, user_prompt)
            return response.strip()
        
        except Exception as e:
            error_msg = str(e)
            
            if "Invalid target domain" in error_msg or "도메인 오류" in error_msg:
                return self._rule_based_stock_analysis(stock_data)
            
            return f"⚠️ AI 분석을 사용하려면 LLM API가 정상 작동해야 합니다.\n\n에러: {error_msg}\n\n기본 분석을 제공합니다:\n{self._fallback_stock_analysis(stock_data)}"
    
    def _get_sentiment_label(self, score: int) -> str:
        """감정 점수에 따른 라벨 반환"""
        if score >= 70:
            return "매우 긍정"
        elif score >= 50:
            return "긍정"
        elif score >= 30:
            return "부정"
        else:
            return "매우 부정"
    
    def _rule_based_stock_analysis(self, stock_data: Dict) -> str:
        """규칙 기반 종목 분석 (LLM API 실패 시 대체)"""
        stock_name = stock_data.get('stock_name', '종목')
        price = stock_data.get('price', 0)
        change_pct = stock_data.get('change_pct', 0)
        sentiment_score = stock_data.get('sentiment_score', 50)
        volume = stock_data.get('volume', 0)
        
        analysis = f"""📊 {stock_name} 종목 분석

💹 현재 시장 상황:
- 현재가: {price:,.0f}원
- 등락률: {change_pct:+.2f}%
- 거래량: {volume:,}주

🎯 감정 점수 분석:
- 감정 점수: {sentiment_score}/100 ({self._get_sentiment_label(sentiment_score)})
"""
        
        if sentiment_score >= 70:
            analysis += "- 시장 여론이 매우 긍정적입니다. 과열 가능성을 주의하세요.\n"
        elif sentiment_score >= 50:
            analysis += "- 시장 여론이 긍정적입니다. 지속적인 모니터링이 필요합니다.\n"
        elif sentiment_score >= 30:
            analysis += "- 시장 여론이 부정적입니다. 신중한 접근이 필요합니다.\n"
        else:
            analysis += "- 시장 여론이 매우 부정적입니다. 리스크 관리에 주의하세요.\n"
        
        if change_pct > 5:
            analysis += "\n⚠️ 주의: 큰 폭의 상승이 있었습니다. 변동성에 주의하세요.\n"
        elif change_pct < -5:
            analysis += "\n⚠️ 주의: 큰 폭의 하락이 있었습니다. 추가 하락 가능성을 고려하세요.\n"
        
        analysis += "\n💡 투자 조언:\n"
        analysis += "- 감정 점수와 가격 움직임을 함께 고려하여 판단하세요.\n"
        analysis += "- 최신 뉴스와 커뮤니티 반응을 지속적으로 모니터링하세요.\n"
        analysis += "- 단기 변동성에 휘둘리지 않고 장기 관점에서 투자하세요.\n"
        
        return analysis
    
    def _fallback_stock_analysis(self, stock_data: Dict) -> str:
        """기본 종목 분석 (에러 발생 시)"""
        return self._rule_based_stock_analysis(stock_data)
    
    def answer_question(self, question: str, portfolio_data: Dict) -> str:
        """
        포트폴리오에 대한 질문에 답변
        
        Args:
            question: 사용자 질문
            portfolio_data: 포트폴리오 데이터
        
        Returns:
            답변 텍스트
        """
        # 증권 관련 질문인지 확인
        if not self._is_stock_related_question(question):
            return "죄송합니다. 이 서비스는 증권 및 포트폴리오 관련 질문만 답변할 수 있습니다.\n\n다음과 같은 질문을 해주세요:\n• 포트폴리오 비중, 배분\n• 종목 추천, 분석\n• 감정 점수, 시장 여론\n• 위험도, 리스크 분석\n• 주식, 투자 관련 질문"
        
        holdings = portfolio_data.get('holdings', [])
        total_value = portfolio_data.get('total_value', 0)
        
        if not holdings:
            return "포트폴리오에 보유 종목이 없어 분석할 수 없습니다."
        
        # 관련 뉴스 수집 (질문과 관련된 종목의 뉴스만)
        news_context = self._collect_news_titles(holdings, limit_per_stock=2)
        portfolio_summary = self._format_portfolio_data(holdings, total_value)
        
        system_prompt = """당신은 전문 투자 상담사입니다. 사용자의 포트폴리오와 최신 시장 뉴스를 바탕으로 
정확하고 실용적인 답변을 제공해야 합니다. 투자 조언은 신중하게 제공하되, 최종 결정은 사용자가 내리도록 안내하세요.
반드시 증권, 주식, 투자, 포트폴리오 관련 질문에만 답변하세요."""

        user_prompt = f"""사용자 질문: {question}

포트폴리오 정보:
{portfolio_summary}

관련 뉴스:
{news_context}

위 정보를 바탕으로 질문에 대해 구체적이고 실용적인 답변을 제공해주세요. 
한국어로 답변하고, 필요시 데이터를 인용하여 설명해주세요."""

        try:
            response = self._call_llm_api(system_prompt, user_prompt)
            return response.strip()
        
        except Exception as e:
            error_msg = str(e)
            error_type = type(e).__name__
            
            # "Invalid target domain" 에러인 경우 규칙 기반 답변 제공
            if "Invalid target domain" in error_msg or "도메인 오류" in error_msg:
                return self._rule_based_answer(question, portfolio_data)
            
            return f"답변 생성 중 오류가 발생했습니다.\n\n에러 타입: {error_type}\n에러 메시지: {error_msg}"
    
    def _call_llm_api(self, system_prompt: str, user_prompt: str) -> str:
        """
        SSAFY GMS API를 호출하여 LLM 응답을 받아옵니다
        OpenAI API와 동일한 형식을 사용합니다.
        
        Args:
            system_prompt: 시스템 프롬프트
            user_prompt: 사용자 프롬프트
        
        Returns:
            LLM 응답 텍스트
        """
        # OpenAI API 형식으로 요청 (SSAFY GMS API는 OpenAI와 동일한 형식)
        payload = {
            "model": self.model,  # 기본 모델 (필요시 설정에서 변경 가능)
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 1500
        }
        
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "https://gms.ssafy.io/",
            "Origin": "https://gms.ssafy.io",
            "Host": "gms.ssafy.io"
        }
        
        # API 키가 있으면 헤더에 추가 (OpenAI 형식)
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        try:
            response = requests.post(
                self.api_url,
                json=payload,
                headers=headers,
                timeout=30
            )
            
            # 응답 상태 확인
            if response.status_code != 200:
                # 에러 응답도 JSON일 수 있음
                try:
                    error_data = response.json()
                    error_msg = error_data.get("message", error_data.get("error", {}).get("message", f"HTTP {response.status_code}"))
                    
                    # "Invalid target domain" 에러에 대한 안내
                    if "Invalid target domain" in error_msg or "target domain" in error_msg.lower():
                        raise Exception(
                            f"도메인 오류: {error_msg}\n\n"
                            f"SSAFY GMS API는 특정 도메인에서만 호출이 허용됩니다.\n"
                            f"다음 사항을 확인해주세요:\n"
                            f"1. SSAFY 내부 네트워크에서 호출하는지 확인\n"
                            f"2. 허용된 도메인/호스트로 요청하는지 확인\n"
                            f"3. API 키나 인증 토큰이 필요한지 확인\n"
                            f"4. SSAFY 관리자에게 허용된 도메인 목록 문의"
                        )
                    
                    raise Exception(f"API 오류 ({response.status_code}): {error_msg}")
                except Exception as e:
                    # 이미 상세한 에러 메시지가 있으면 그대로 사용
                    if "도메인 오류" in str(e):
                        raise
                    raise Exception(f"API 오류 ({response.status_code}): {response.text}")
            
            # OpenAI 형식 응답 파싱
            result = response.json()
            
            # OpenAI API 응답 형식: {"choices": [{"message": {"content": "..."}}]}
            if isinstance(result, dict):
                if "choices" in result and len(result["choices"]) > 0:
                    message = result["choices"][0].get("message", {})
                    content = message.get("content", "")
                    if content:
                        return content
                
                # 에러 응답 처리
                if "error" in result:
                    error_info = result["error"]
                    error_msg = error_info.get("message", "알 수 없는 오류")
                    raise Exception(f"API 오류: {error_msg}")
                
                # 다른 형식의 응답 (fallback)
                if "message" in result and result.get("statusCode") != 200:
                    raise Exception(result.get("message", "알 수 없는 오류"))
            
            # 예상치 못한 응답 형식
            raise Exception(f"예상치 못한 응답 형식: {json.dumps(result, ensure_ascii=False)}")
        
        except requests.exceptions.Timeout:
            raise Exception("API 호출 시간 초과 (30초)")
        except requests.exceptions.RequestException as e:
            raise Exception(f"API 호출 실패: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"응답 파싱 실패: {str(e)}")
        except Exception as e:
            raise Exception(f"알 수 없는 오류: {str(e)}")
    
    def _collect_news_titles(self, holdings: List[Dict], limit_per_stock: int = 3) -> str:
        """
        포트폴리오 종목들의 최신 뉴스 제목을 수집 (토큰 효율을 위해 제목만)
        
        Args:
            holdings: 보유 종목 리스트
            limit_per_stock: 종목당 최대 뉴스 개수
        
        Returns:
            뉴스 제목들을 포맷팅한 문자열
        """
        news_titles = []
        
        for holding in holdings[:10]:  # 최대 10개 종목만 (토큰 절약)
            stock_name = holding.get('stock_name', '')
            if not stock_name:
                continue
            
            try:
                # 네이버 뉴스 검색 (제목만, 최신순)
                news_items = self.news_service.search_by_keyword(
                    keyword=stock_name,
                    display=limit_per_stock,
                    sort='date',
                    persist=False  # DB 저장 안 함 (조회만)
                )
                
                if news_items:
                    titles = [item.get('title', '') for item in news_items[:limit_per_stock]]
                    if titles:
                        news_titles.append(f"{stock_name}: {', '.join(titles)}")
            
            except Exception as e:
                # 뉴스 수집 실패 시 무시하고 계속
                continue
        
        if not news_titles:
            return "최신 뉴스 정보가 없습니다."
        
        return "\n".join(news_titles[:15])  # 최대 15개 뉴스만 (토큰 절약)
    
    def _format_portfolio_data(self, holdings: List[Dict], total_value: float) -> str:
        """
        포트폴리오 데이터를 효율적으로 포맷팅 (토큰 절약)
        실제 숫자 데이터를 정확히 반영
        
        Args:
            holdings: 보유 종목 리스트
            total_value: 총 자산 가치
        
        Returns:
            포맷팅된 문자열
        """
        # 실제 총 자산 재계산 (정확성 보장)
        actual_total = sum(h.get('total_value', 0) for h in holdings)
        if actual_total > 0:
            total_value = actual_total
        
        lines = [
            f"총 자산: {total_value:,.0f}원",
            f"보유 종목 수: {len(holdings)}개",
            ""
        ]
        
        # 업종별 그룹화
        sector_data = {}
        for holding in holdings:
            sector = holding.get('sector', '기타')
            if sector not in sector_data:
                sector_data[sector] = []
            sector_data[sector].append(holding)
        
        # 업종별 요약
        for sector, sector_holdings in sector_data.items():
            sector_total = sum(h.get('total_value', 0) for h in sector_holdings)
            sector_weight = (sector_total / total_value * 100) if total_value > 0 else 0
            
            lines.append(f"[{sector}] 비중: {sector_weight:.1f}% (총 {sector_total:,.0f}원)")
            
            # 각 종목 정보 (실제 데이터 반영)
            for h in sector_holdings[:5]:  # 업종당 최대 5개
                name = h.get('stock_name', 'N/A')
                quantity = h.get('quantity', 0)
                price = h.get('current_price', 0)
                total_val = h.get('total_value', 0)
                weight = h.get('weight', 0)
                score = h.get('sentiment_score', 50)
                
                # 실제 데이터를 정확히 표시
                lines.append(
                    f"  - {name}: {quantity}주 × {price:,.0f}원 = {total_val:,.0f}원 "
                    f"({weight:.1f}%), 감정점수 {score}점"
                )
            
            if len(sector_holdings) > 5:
                lines.append(f"  ... 외 {len(sector_holdings) - 5}개 종목")
            lines.append("")
        
        # 전체 요약 추가
        if holdings:
            avg_score = sum(h.get('sentiment_score', 50) for h in holdings) / len(holdings)
            lines.append(f"\n포트폴리오 평균 감정 점수: {avg_score:.1f}점")
        
        return "\n".join(lines)
    
    def _fallback_analysis(self, holdings: List[Dict], total_value: float) -> str:
        """API 실패 시 기본 분석 제공"""
        if not holdings:
            return "포트폴리오에 보유 종목이 없습니다."
        
        scores = [h.get('sentiment_score', 50) for h in holdings]
        avg_score = sum(scores) / len(scores) if scores else 50
        
        return f"""기본 분석:
- 총 자산: {total_value:,.0f}원
- 보유 종목: {len(holdings)}개
- 평균 감정 점수: {avg_score:.1f}점

AI 분석을 사용하려면 LLM API가 정상 작동해야 합니다."""
    
    def _rule_based_analysis(self, holdings: List[Dict], total_value: float, news_context: str) -> str:
        """규칙 기반 분석 (LLM API 사용 불가 시)"""
        if not holdings:
            return "포트폴리오에 보유 종목이 없습니다."
        
        # 업종별 비중 분석
        sector_weights = {}
        for holding in holdings:
            sector = holding.get('sector', '기타')
            weight = holding.get('weight', 0)
            sector_weights[sector] = sector_weights.get(sector, 0) + weight
        
        sorted_sectors = sorted(sector_weights.items(), key=lambda x: x[1], reverse=True)
        
        # 감정 점수 분석
        scores = [h.get('sentiment_score', 50) for h in holdings]
        avg_score = sum(scores) / len(scores) if scores else 50
        high_sentiment = [h for h in holdings if h.get('sentiment_score', 50) >= 70]
        low_sentiment = [h for h in holdings if h.get('sentiment_score', 50) <= 30]
        
        # 리밸런싱 제안
        high_weight_stocks = [h for h in holdings if h.get('weight', 0) >= 50]
        
        analysis = f"""📊 포트폴리오 분석 결과

💰 자산 구성
총 자산: {total_value:,.0f}원
보유 종목 수: {len(holdings)}개

🏢 업종별 비중"""
        
        for sector, weight in sorted_sectors[:5]:
            analysis += f"\n  • {sector}: {weight:.1f}%"
        
        if len(sorted_sectors) == 1:
            analysis += "\n\n⚠️ 단일 업종 집중: 리스크가 높을 수 있습니다."
        elif len(sorted_sectors) <= 3:
            analysis += "\n\n💡 업종 분산: 적절한 수준입니다."
        else:
            analysis += "\n\n✅ 업종 분산: 잘 분산되어 있습니다."
        
        analysis += f"\n\n📈 시장 감정 분석\n평균 감정 점수: {avg_score:.1f}점\n"
        
        if high_sentiment:
            analysis += f"\n긍정 여론 종목 ({len(high_sentiment)}개):\n"
            for h in high_sentiment[:3]:
                analysis += f"  • {h.get('stock_name', 'N/A')}: {h.get('sentiment_score', 0)}점\n"
        
        if low_sentiment:
            analysis += f"\n부정 여론 종목 ({len(low_sentiment)}개):\n"
            for h in low_sentiment[:3]:
                analysis += f"  • {h.get('stock_name', 'N/A')}: {h.get('sentiment_score', 0)}점\n"
        
        analysis += "\n⚖️ 리밸런싱 제안\n"
        if high_weight_stocks:
            analysis += "특정 종목에 과도하게 집중되어 있습니다:\n"
            for h in high_weight_stocks:
                analysis += f"  • {h.get('stock_name', 'N/A')}: {h.get('weight', 0):.1f}%\n"
            analysis += "\n분산 투자를 고려해보세요."
        else:
            analysis += "현재 포트폴리오 비중이 적절하게 분산되어 있습니다."
        
        if news_context and news_context != "최신 뉴스 정보가 없습니다.":
            analysis += f"\n\n📰 최신 뉴스 요약\n{news_context[:200]}..." if len(news_context) > 200 else f"\n\n📰 최신 뉴스 요약\n{news_context}"
        
        analysis += "\n\n💡 투자 조언\n현재 포트폴리오를 지속적으로 모니터링하고, 시장 상황에 따라 적절히 리밸런싱하는 것을 권장합니다."
        
        return analysis
    
    def _rule_based_answer(self, question: str, portfolio_data: Dict) -> str:
        """규칙 기반 질문 답변 (LLM API 사용 불가 시)"""
        holdings = portfolio_data.get('holdings', [])
        question_lower = question.lower()
        
        if '비중' in question_lower or '배분' in question_lower or '분산' in question_lower:
            return self._answer_allocation_question(portfolio_data)
        elif '감정' in question_lower or '점수' in question_lower or '여론' in question_lower:
            return self._answer_sentiment_question(portfolio_data)
        elif '추천' in question_lower or '추가' in question_lower or '종목' in question_lower:
            return self._answer_recommendation_question(portfolio_data)
        elif '위험' in question_lower or '리스크' in question_lower:
            return self._answer_risk_question(portfolio_data)
        else:
            return f"'{question}'에 대한 답변을 준비 중입니다.\n\n현재 포트폴리오를 분석하여 더 구체적인 답변을 제공할 수 있습니다. 구체적인 질문을 해주시면 더 정확한 답변을 드릴 수 있습니다."
    
    def _answer_allocation_question(self, portfolio_data: Dict) -> str:
        """비중 관련 질문 답변"""
        holdings = portfolio_data.get('holdings', [])
        if not holdings:
            return "포트폴리오에 보유 종목이 없어 분석할 수 없습니다."
        
        sector_weights = {}
        for holding in holdings:
            sector = holding.get('sector', '기타')
            weight = holding.get('weight', 0)
            sector_weights[sector] = sector_weights.get(sector, 0) + weight
        
        answer = "현재 포트폴리오의 업종별 비중은 다음과 같습니다:\n\n"
        for sector, weight in sorted(sector_weights.items(), key=lambda x: x[1], reverse=True):
            answer += f"• {sector}: {weight:.1f}%\n"
        
        return answer
    
    def _answer_sentiment_question(self, portfolio_data: Dict) -> str:
        """감정 점수 관련 질문 답변"""
        holdings = portfolio_data.get('holdings', [])
        if not holdings:
            return "포트폴리오에 보유 종목이 없어 분석할 수 없습니다."
        
        scores = [h.get('sentiment_score', 50) for h in holdings]
        avg_score = sum(scores) / len(scores) if scores else 50
        
        answer = f"현재 포트폴리오의 평균 감정 점수는 {avg_score:.1f}점입니다.\n\n"
        
        if avg_score >= 70:
            answer += "전반적으로 긍정적인 시장 여론이 형성되어 있습니다."
        elif avg_score <= 30:
            answer += "시장 여론이 부정적인 편입니다. 주의 깊은 관찰이 필요합니다."
        else:
            answer += "시장 여론이 중립적인 수준입니다."
        
        return answer
    
    def _answer_recommendation_question(self, portfolio_data: Dict) -> str:
        """추천 관련 질문 답변"""
        holdings = portfolio_data.get('holdings', [])
        if not holdings:
            return "포트폴리오에 종목을 추가하여 분석을 시작하세요."
        
        sorted_by_sentiment = sorted(holdings, key=lambda x: x.get('sentiment_score', 50), reverse=True)
        top_stock = sorted_by_sentiment[0] if sorted_by_sentiment else None
        
        if top_stock:
            answer = f"현재 포트폴리오에서 시장 감정이 가장 긍정적인 종목은 {top_stock.get('stock_name', 'N/A')}입니다.\n"
            answer += f"감정 점수: {top_stock.get('sentiment_score', 0)}점\n\n"
            answer += "다만, 단순 감정 점수만으로 투자 결정을 하기보다는 종합적인 분석을 권장합니다."
        else:
            answer = "추천할 종목을 찾을 수 없습니다."
        
        return answer
    
    def _answer_risk_question(self, portfolio_data: Dict) -> str:
        """위험 관련 질문 답변"""
        holdings = portfolio_data.get('holdings', [])
        if not holdings:
            return "포트폴리오에 보유 종목이 없어 위험 분석을 할 수 없습니다."
        
        high_weight = [h for h in holdings if h.get('weight', 0) >= 50]
        
        answer = "포트폴리오 위험 분석:\n\n"
        
        if high_weight:
            answer += "⚠️ 특정 종목에 과도하게 집중되어 있어 리스크가 높습니다.\n"
            answer += "분산 투자를 통해 리스크를 줄이는 것을 권장합니다.\n\n"
        else:
            answer += "✅ 현재 포트폴리오는 적절하게 분산되어 있습니다.\n\n"
        
        low_sentiment = [h for h in holdings if h.get('sentiment_score', 50) <= 30]
        if low_sentiment:
            answer += f"📉 감정 점수가 낮은 종목이 {len(low_sentiment)}개 있습니다. 주의 깊은 관찰이 필요합니다."
        
        return answer
    
    def _is_stock_related_question(self, question: str) -> bool:
        """
        질문이 증권/주식/투자 관련인지 확인
        
        Args:
            question: 사용자 질문
        
        Returns:
            증권 관련이면 True, 아니면 False
        """
        question_lower = question.lower()
        
        # 증권 관련 키워드
        stock_keywords = [
            '주식', '증권', '투자', '포트폴리오', '종목', '주가', '시장',
            '비중', '배분', '분산', '감정', '점수', '여론', '추천',
            '위험', '리스크', '자산', '보유', '매수', '매도', '매매',
            '수익', '손익', '손실', '수익률', '배당', '배당금',
            '업종', '섹터', '시가총액', '거래량', '거래대금',
            '삼성전자', 'sk하이닉스', '카카오', '네이버', 'lg', '현대',
            '코스피', '코스닥', '지수', '상승', '하락', '상승세', '하락세'
        ]
        
        # 일반적인 질문 키워드 (증권과 무관)
        non_stock_keywords = [
            '날씨', '음식', '영화', '게임', '여행', '운동', '취미',
            '공부', '학습', '학교', '과제', '시험', '직업', '취업',
            '건강', '병원', '약', '의료', '연애', '결혼', '가족',
            '요리', '레시피', '쇼핑', '패션', '뷰티', '화장품'
        ]
        
        # 일반적인 질문이면 False
        for keyword in non_stock_keywords:
            if keyword in question_lower:
                return False
        
        # 증권 관련 키워드가 하나라도 있으면 True
        for keyword in stock_keywords:
            if keyword in question_lower:
                return True
        
        # 키워드가 없으면 질문의 의도를 LLM으로 확인 (간단한 체크)
        # 너무 짧은 질문이나 명확하지 않은 경우는 증권 관련으로 간주하지 않음
        if len(question.strip()) < 3:
            return False
        
        # 기본적으로 증권 관련으로 간주 (LLM이 판단하도록)
        return True
