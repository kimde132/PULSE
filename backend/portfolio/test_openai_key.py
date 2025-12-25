"""
OpenAI API 키 검증 스크립트
python manage.py shell < portfolio/test_openai_key.py
또는
python -c "from portfolio.services.llm_service import PortfolioLLMService; service = PortfolioLLMService(); print('API 키 검증 성공!')"
"""
import os
import sys
import django

# Django 설정
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.conf import settings
from openai import OpenAI

def test_openai_key():
    """OpenAI API 키를 테스트합니다"""
    api_key = settings.OPENAI_API_KEY
    
    print("=" * 50)
    print("OpenAI API 키 검증 테스트")
    print("=" * 50)
    
    # 1. API 키 존재 확인
    if not api_key:
        print("[ERROR] OPENAI_API_KEY가 설정되지 않았습니다.")
        print("   .env 파일에 OPENAI_API_KEY=sk-... 를 추가해주세요.")
        return False
    
    # API 키 형식 확인 (sk-로 시작하는지)
    if not api_key.startswith('sk-'):
        print(f"[WARNING] API 키 형식이 올바르지 않을 수 있습니다.")
        print(f"   현재 키 시작: {api_key[:10]}...")
        print(f"   OpenAI API 키는 보통 'sk-'로 시작합니다.")
    
    print(f"[OK] API 키가 설정되어 있습니다: {api_key[:10]}...{api_key[-4:]}")
    print()
    
    # 2. 실제 API 호출 테스트
    print("OpenAI API 연결 테스트 중...")
    try:
        client = OpenAI(api_key=api_key)
        
        # 간단한 테스트 요청
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "user", "content": "안녕하세요"}
            ],
            max_tokens=10
        )
        
        print("[SUCCESS] API 키가 유효합니다!")
        print(f"   테스트 응답: {response.choices[0].message.content}")
        return True
        
    except Exception as e:
        error_msg = str(e)
        error_type = type(e).__name__
        
        print(f"[FAIL] API 호출 실패")
        print(f"   에러 타입: {error_type}")
        print(f"   에러 메시지: {error_msg}")
        print()
        
        # 에러 타입별 안내
        if 'authentication' in error_msg.lower() or 'api key' in error_msg.lower() or 'invalid' in error_msg.lower():
            print("[해결 방법]")
            print("   1. OpenAI 웹사이트(https://platform.openai.com/api-keys)에서 API 키를 확인하세요")
            print("   2. API 키가 활성화되어 있는지 확인하세요")
            print("   3. .env 파일의 OPENAI_API_KEY 값이 정확한지 확인하세요")
            print("   4. 서버를 재시작했는지 확인하세요")
        elif 'rate limit' in error_msg.lower():
            print("[해결 방법]")
            print("   - API 사용량이 초과되었습니다. 잠시 후 다시 시도하세요")
        elif 'insufficient_quota' in error_msg.lower():
            print("[해결 방법]")
            print("   - OpenAI 계정에 결제 정보를 추가하고 크레딧을 충전하세요")
            print("   - https://platform.openai.com/account/billing 에서 확인하세요")
        else:
            print("[해결 방법]")
            print("   - 네트워크 연결을 확인하세요")
            print("   - OpenAI 서비스 상태를 확인하세요")
        
        return False

if __name__ == "__main__":
    test_openai_key()

