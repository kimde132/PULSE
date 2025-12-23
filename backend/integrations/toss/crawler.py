# backend/integrations/toss/crawler.py
import time
import traceback
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

class TossCrawler:
    def __init__(self):
        chrome_options = Options()
        # chrome_options.add_argument("--headless") # 디버깅 때는 주석 처리
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)

    def crawl_comments(self, stock_name, limit=10):
        comments_list = []
        try:
            # 1. 메인 접속
            self.driver.get("https://www.tossinvest.com/")
            wait = WebDriverWait(self.driver, 15)
            
            # 2. 검색
            body = wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(1)
            body.send_keys("/")
            
            search_input = wait.until(
                EC.visibility_of_element_located((By.XPATH, "//input[@placeholder='검색어를 입력해주세요']"))
            )
            search_input.clear()
            search_input.send_keys(stock_name)
            time.sleep(0.5)
            search_input.send_keys(Keys.ENTER)
            
            # 3. 상세 페이지 진입 대기 (URL 변화 감지)
            time.sleep(3) 
            
            # 4. [핵심] 커뮤니티 탭으로 바로 이동 (클릭 말고 URL 조작)
            current_url = self.driver.current_url
            
            # 만약 검색 결과가 아니라 바로 상세 페이지로 갔다면 (/stocks/코드 형태)
            if "/stocks/" in current_url and "/community" not in current_url:
                # URL 끝에 /community를 붙여서 바로 이동
                # 예: .../stocks/KR7005930003 -> .../stocks/KR7005930003/community
                target_url = current_url.split("?")[0].rstrip("/") + "/community"
                self.driver.get(target_url)
                print(f"[{stock_name}] 커뮤니티 URL 직접 이동: {target_url}")
                time.sleep(2)
            
            # 5. 댓글 수집
            try:
                # article 태그가 나올 때까지 기다림
                wait.until(EC.presence_of_element_located((By.TAG_NAME, "article")))
            except:
                print(f"[{stock_name}] 댓글 영역 로딩 실패 (URL: {self.driver.current_url})")
                return []
            
            # 스크롤 조금 내려서 더 로딩
            for _ in range(3):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)

            # 내용 추출
            articles = self.driver.find_elements(By.CSS_SELECTOR, "article.comment")
            for article in articles:
                if len(comments_list) >= limit:
                    break
                try:
                    # 본문 클래스(_60z0ev1) 찾기
                    text_el = article.find_element(By.CSS_SELECTOR, "span._60z0ev1")
                    text = text_el.text.strip()
                    if text:
                        comments_list.append(text)
                except:
                    continue
                    
        except Exception as e:
            print(f"[{stock_name}] 크롤링 에러: {str(e)}")
            # print(traceback.format_exc()) # 필요 시 주석 해제하여 상세 로그 확인
        
        return comments_list

    def close(self):
        try:
            self.driver.quit()
        except:
            pass