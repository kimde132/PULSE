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
        # chrome_options.add_argument("--headless") # 디버깅 때는 주석 처리 (실제 배포 시 해제 권장)
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)

    def crawl_comments(self, stock_name, limit=10):
        comments_data = [] # [변경] 단순 리스트가 아니라 딕셔너리를 담을 리스트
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
            
            # 3. 상세 페이지 진입 대기
            time.sleep(3) 
            
            # 4. 커뮤니티 URL로 이동 (URL 조작 방식)
            current_url = self.driver.current_url
            if "/stocks/" in current_url:
                parts = current_url.split("/stocks/")
                if len(parts) > 1:
                    stock_code_part = parts[1].split("/")[0]
                    target_url = f"{parts[0]}/stocks/{stock_code_part}/community"
                    
                    if self.driver.current_url != target_url:
                        self.driver.get(target_url)
                        print(f"[{stock_name}] 커뮤니티 URL 이동: {target_url}")
                        time.sleep(2)

            # 5. 최신순 정렬 클릭 로직
            try:
                sort_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), '인기순')]")))
                sort_btn.click()
                time.sleep(0.5)
                
                # latest_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), '최신순')]")))
                # latest_btn.click()
                # print(f"[{stock_name}] 최신순 정렬 변경 완료")
                # time.sleep(2)
            except Exception:
                pass

            # 6. 댓글 수집
            try:
                wait.until(EC.presence_of_element_located((By.TAG_NAME, "article")))
            except:
                print(f"[{stock_name}] 댓글 영역 로딩 실패")
                return []
            
            # 스크롤 (데이터 확보를 위해)
            for _ in range(10):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)

            articles = self.driver.find_elements(By.CSS_SELECTOR, "article.comment")
            for article in articles:
                if len(comments_data) >= limit:
                    break
                try:
                    # 본문 내용 추출
                    text_el = article.find_element(By.CSS_SELECTOR, "span._60z0ev1")
                    text = text_el.text.strip()
                    
                    # [추가] 시간 텍스트 추출
                    try:
                        time_el = article.find_element(By.TAG_NAME, "time")
                        time_text = time_el.text.strip()
                    except:
                        time_text = "방금 전" # 실패 시 기본값

                    if text:
                        # [변경] 딕셔너리 형태로 저장
                        comments_data.append({
                            'text': text,
                            'time_str': time_text
                        })
                except:
                    continue
                    
        except Exception as e:
            print(f"[{stock_name}] 크롤링 에러: {str(e)}")
        
        return comments_data

    def close(self):
        try:
            self.driver.quit()
        except:
            pass