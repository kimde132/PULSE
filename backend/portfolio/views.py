"""
포트폴리오 LLM API 뷰
"""
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
import json

from .services.llm_service import PortfolioLLMService


@api_view(['POST'])
def analyze_portfolio(request):
    """
    포트폴리오 분석 API
    POST /api/portfolio/analyze/
    """
    try:
        portfolio_data = request.data
        
        service = PortfolioLLMService()
        analysis = service.analyze_portfolio(portfolio_data)
        
        return Response({
            'success': True,
            'analysis': analysis
        }, status=status.HTTP_200_OK)
    
    except ValueError as e:
        # API 키 미설정 등 초기화 오류
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"포트폴리오 분석 초기화 오류: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    except Exception as e:
        # 에러 로그 출력
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"포트폴리오 분석 API 오류: {str(e)}", exc_info=True)
        
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def analyze_stock(request):
    """
    단일 종목 분석 API
    POST /api/portfolio/analyze-stock/
    """
    try:
        stock_data = request.data
        
        service = PortfolioLLMService()
        analysis = service.analyze_stock(stock_data)
        
        return Response({
            'success': True,
            'analysis': analysis
        }, status=status.HTTP_200_OK)
    
    except ValueError as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"종목 분석 초기화 오류: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"종목 분석 API 오류: {str(e)}", exc_info=True)
        
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def ask_question(request):
    """
    포트폴리오 질문 답변 API
    POST /api/portfolio/ask/
    Body: {
        "question": "질문 내용",
        "portfolio_data": {...}
    }
    """
    try:
        question = request.data.get('question', '')
        portfolio_data = request.data.get('portfolio_data', {})
        
        if not question:
            return Response({
                'success': False,
                'error': '질문이 필요합니다.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        service = PortfolioLLMService()
        answer = service.answer_question(question, portfolio_data)
        
        return Response({
            'success': True,
            'answer': answer
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

