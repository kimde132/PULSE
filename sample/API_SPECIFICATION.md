# Pulse API 명세서

## 목차
1. [주식 관련 API](#1-주식-관련-api)
2. [포트폴리오 관련 API](#2-포트폴리오-관련-api)
3. [AI 분석 API](#3-ai-분석-api)
4. [시장 온도 API](#4-시장-온도-api)
5. [미디어 관련 API](#5-미디어-관련-api)
6. [데이터 수집 API](#6-데이터-수집-api)
7. [인증 관련 API](#7-인증-관련-api)

---

## 1. 주식 관련 API

### 1.1 시장 현황 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/api/stocks/home/` |
| **설명** | 시장 현황 데이터 전체 목록 조회 (시가총액 상위 50개) |
| **Request** | 없음 |
| **Response (예시)** | ```json<br>[<br>  {<br>    "stock_id": "005930",<br>    "stock_name": "삼성전자",<br>    "price": 72000,<br>    "change_rate": 1.2,<br>    "volume": 1234567,<br>    "trend": [70000, 71000, 72000],<br>    "sentiment_score": 65,<br>    "industry": "전기·전자"<br>  },<br>  ...<br>]``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 1.2 종목 차트 데이터 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/api/stocks/<stock_id>/chart/` |
| **설명** | 특정 종목의 차트 데이터 조회 (최대 30일) |
| **Request** | 없음 (URL 파라미터: `stock_id`) |
| **Response (예시)** | ```json<br>[<br>  {<br>    "date": "2025-01-15",<br>    "close_price": 72000,<br>    "sentiment_score": 65<br>  },<br>  {<br>    "date": "2025-01-14",<br>    "close_price": 71000,<br>    "sentiment_score": 63<br>  },<br>  ...<br>]``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 1.3 종목 검색

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/api/stocks/search/` |
| **설명** | 종목명 또는 종목코드로 종목 검색 |
| **Request** | Query Parameter: `q` (검색어) |
| **Response (예시)** | ```json<br>[<br>  {<br>    "stock_id": "005930",<br>    "stock_name": "삼성전자",<br>    "market_cap": 500000000000000,<br>    "industry": "전기·전자",<br>    "current_price": 72000,<br>    "change_rate": 1.2,<br>    "sentiment_score": 65<br>  },<br>  ...<br>]``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 1.4 종목 뉴스 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/api/stocks/<stock_id>/news/` |
| **설명** | 특정 종목의 관련 뉴스 조회 |
| **Request** | Query Parameters:<br>- `display` (선택, 기본값: 10, 최대: 30)<br>- `sort` (선택, "date" 또는 "sim", 기본값: "date")<br>- `persist` (선택, "1" 또는 "0", 기본값: "1") |
| **Response (예시)** | ```json<br>{<br>  "stock_id": "005930",<br>  "keyword": "삼성전자",<br>  "count": 10,<br>  "items": [<br>    {<br>      "title": "삼성전자, 반도체 수주 증가",<br>      "description": "...",<br>      "link": "https://...",<br>      "pubDate": "2025-01-15T10:00:00"<br>    },<br>    ...<br>  ]<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 1.5 종목 커뮤니티 댓글 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/api/stocks/<stock_id>/comments/` |
| **설명** | 특정 종목의 토스 커뮤니티 댓글 조회 |
| **Request** | Query Parameter: `limit` (선택, 기본값: 50, 최대: 100) |
| **Response (예시)** | ```json<br>{<br>  "stock_id": "005930",<br>  "stock_name": "삼성전자",<br>  "count": 50,<br>  "comments": [<br>    {<br>      "comment_id": 1,<br>      "comment": "삼성전자 주가 상승 기대합니다",<br>      "written_at": "2025-01-15T10:30:00",<br>      "created_at": "2025-01-15T10:30:00"<br>    },<br>    ...<br>  ]<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

## 2. 포트폴리오 관련 API

### 2.1 포트폴리오 목록 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/api/stocks/portfolio/` |
| **설명** | 현재 로그인한 사용자의 포트폴리오 목록 조회 |
| **Request** | 없음 |
| **Response (예시)** | ```json<br>[<br>  {<br>    "id": 1,<br>    "stock": "005930",<br>    "stock_id": "005930",<br>    "stock_name": "삼성전자",<br>    "quantity": 10,<br>    "current_price": 72000,<br>    "sector": "전기·전자",<br>    "sentiment_score": 65<br>  },<br>  ...<br>]``` |
| **인증 필요 여부** | 필요 (Token 인증) |

---

### 2.2 포트폴리오 종목 추가

| 항목 | 내용 |
|------|------|
| **Method** | POST |
| **Endpoint** | `/api/stocks/portfolio/` |
| **설명** | 포트폴리오에 종목 추가 (이미 있으면 수량 추가) |
| **Request** | ```json<br>{<br>  "stock_id": "005930",<br>  "quantity": 5<br>}``` |
| **Response (예시)** | ```json<br>{<br>  "message": "삼성전자 포트폴리오 추가 완료!"<br>}```<br>또는<br>```json<br>{<br>  "message": "추가 매수 완료! (총 15주)"<br>}``` |
| **인증 필요 여부** | 필요 (Token 인증) |

---

### 2.3 포트폴리오 종목 수정

| 항목 | 내용 |
|------|------|
| **Method** | PUT |
| **Endpoint** | `/api/stocks/portfolio/<pk>/` |
| **설명** | 포트폴리오 종목의 보유 수량 수정 |
| **Request** | ```json<br>{<br>  "quantity": 20<br>}``` |
| **Response (예시)** | ```json<br>{<br>  "message": "수량이 수정되었습니다."<br>}``` |
| **인증 필요 여부** | 필요 (Token 인증) |

---

### 2.4 포트폴리오 종목 삭제

| 항목 | 내용 |
|------|------|
| **Method** | DELETE |
| **Endpoint** | `/api/stocks/portfolio/<pk>/` |
| **설명** | 포트폴리오에서 종목 삭제 |
| **Request** | 없음 |
| **Response (예시)** | ```json<br>{<br>  "message": "삭제되었습니다."<br>}```<br>Status Code: 204 |
| **인증 필요 여부** | 필요 (Token 인증) |

---

### 2.5 관심 종목 추가

| 항목 | 내용 |
|------|------|
| **Method** | POST |
| **Endpoint** | `/api/stocks/watchlist/` |
| **설명** | 관심 종목에 추가 |
| **Request** | ```json<br>{<br>  "stock_id": "005930"<br>}``` |
| **Response (예시)** | ```json<br>{<br>  "message": "삼성전자 관심 등록 완료!"<br>}```<br>또는<br>```json<br>{<br>  "message": "이미 관심 종목에 등록되어 있습니다."<br>}``` |
| **인증 필요 여부** | 필요 (Token 인증) |

---

## 3. AI 분석 API

### 3.1 포트폴리오 분석

| 항목 | 내용 |
|------|------|
| **Method** | POST |
| **Endpoint** | `/api/portfolio/analyze/` |
| **설명** | 포트폴리오 전체를 AI로 분석하여 인사이트 제공 |
| **Request** | ```json<br>{<br>  "total_value": 6891000,<br>  "holdings": [<br>    {<br>      "stock_name": "현대차",<br>      "stock_id": "005380",<br>      "sector": "운송장비·부품",<br>      "quantity": 20,<br>      "current_price": 289000,<br>      "total_value": 5780000,<br>      "weight": 84.0,<br>      "sentiment_score": 6<br>    },<br>    ...<br>  ]<br>}``` |
| **Response (예시)** | ```json<br>{<br>  "success": true,<br>  "analysis": "1. 포트폴리오 구성 평가...\n2. 감정 점수 분석...\n..."<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 3.2 단일 종목 분석

| 항목 | 내용 |
|------|------|
| **Method** | POST |
| **Endpoint** | `/api/portfolio/analyze-stock/` |
| **설명** | 단일 종목을 AI로 분석하여 인사이트 제공 |
| **Request** | ```json<br>{<br>  "stock_name": "삼성전자",<br>  "price": 72000,<br>  "change_pct": 1.2,<br>  "sentiment_score": 65,<br>  "volume": 1234567,<br>  "news_titles": ["삼성전자, 반도체 수주 증가", ...],<br>  "comments": [<br>    {<br>      "comment": "삼성전자 주가 상승 기대합니다"<br>    },<br>    ...<br>  ]<br>}``` |
| **Response (예시)** | ```json<br>{<br>  "success": true,<br>  "analysis": "1. 핵심 요약...\n2. 가격 및 거래량 분석...\n..."<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 3.3 포트폴리오 질문 답변

| 항목 | 내용 |
|------|------|
| **Method** | POST |
| **Endpoint** | `/api/portfolio/ask/` |
| **설명** | 포트폴리오에 대한 질문에 AI가 답변 |
| **Request** | ```json<br>{<br>  "question": "내 포트폴리오의 리스크는 무엇인가요?",<br>  "portfolio_data": {<br>    "total_value": 6891000,<br>    "holdings": [...]<br>  }<br>}``` |
| **Response (예시)** | ```json<br>{<br>  "success": true,<br>  "answer": "현재 포트폴리오의 주요 리스크는..."<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

## 4. 시장 온도 API

### 4.1 시장 온도 요약 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/api/market/temperature/` |
| **설명** | 시장 전체 온도 및 통계 조회 |
| **Request** | Query Parameter: `date` (선택, 형식: YYYY-MM-DD, 기본값: 오늘) |
| **Response (예시)** | ```json<br>{<br>  "date": "2025-01-15",<br>  "market_temperature": 65,<br>  "delta_pct": 2.5,<br>  "counts": {<br>    "positive": 120,<br>    "neutral": 50,<br>    "negative": 80<br>  }<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

## 5. 미디어 관련 API

### 5.1 YouTube 영상 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/api/youtube/<stock_id>/` |
| **설명** | 특정 종목의 관련 YouTube 영상 조회 |
| **Request** | 없음 (URL 파라미터: `stock_id`) |
| **Response (예시)** | ```json<br>[<br>  {<br>    "videoId": "abc123",<br>    "title": "삼성전자 주가 전망",<br>    "thumbnail": "https://...",<br>    "publishedAt": "2025-01-15T10:00:00"<br>  },<br>  ...<br>]``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 5.2 뉴스 검색

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/api/news/search/` |
| **설명** | 키워드로 뉴스 검색 |
| **Request** | Query Parameters:<br>- `q` (필수): 검색어<br>- `display` (선택, 기본값: 10, 최대: 100)<br>- `start` (선택, 기본값: 1)<br>- `sort` (선택, "date" 또는 "sim", 기본값: "date")<br>- `persist` (선택, "1" 또는 "0", 기본값: "1") |
| **Response (예시)** | ```json<br>{<br>  "query": "삼성전자",<br>  "count": 10,<br>  "items": [<br>    {<br>      "title": "삼성전자, 반도체 수주 증가",<br>      "description": "...",<br>      "link": "https://...",<br>      "pubDate": "2025-01-15T10:00:00"<br>    },<br>    ...<br>  ]<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

## 6. 데이터 수집 API

### 6.1 데이터 수집 실행/중단 (토글)

| 항목 | 내용 |
|------|------|
| **Method** | POST |
| **Endpoint** | `/integrations/api/trigger-crawling/` |
| **설명** | 데이터 수집 배치를 시작하거나 중단 (토글 기능) |
| **Request** | 없음 |
| **Response (예시)** | ```json<br>{<br>  "success": true,<br>  "message": "데이터 수집이 시작되었습니다.",<br>  "is_running": true<br>}```<br>또는<br>```json<br>{<br>  "success": true,<br>  "message": "데이터 수집이 중단되었습니다.",<br>  "is_running": false<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 6.2 수집 상태 확인

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/integrations/api/trigger-crawling/` |
| **설명** | 현재 데이터 수집 실행 상태 확인 |
| **Request** | 없음 |
| **Response (예시)** | ```json<br>{<br>  "is_running": true,<br>  "message": "현재 수집 상태입니다."<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 6.3 수집 통계 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/integrations/api/stats/` |
| **설명** | 최근 24시간 및 전체 데이터 수집 통계 조회 |
| **Request** | 없음 |
| **Response (예시)** | ```json<br>{<br>  "recent_runs": 5,<br>  "total_runs": 100,<br>  "recent_videos": 150,<br>  "total_videos": 5000,<br>  "recent_news": 200,<br>  "total_news": 10000,<br>  "recent_comments": 300,<br>  "total_comments": 15000,<br>  "recent_sentiment": 50,<br>  "total_sentiment": 2000,<br>  "latest_run": {<br>    "run_id": 100,<br>    "collected_at": "2025-01-15T10:30:00",<br>    "status": "completed",<br>    "source_type": "youtube"<br>  }<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 6.4 실행단위 목록 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/integrations/api/runs/` |
| **설명** | 데이터 수집 실행단위 전체 목록 조회 |
| **Request** | 없음 |
| **Response (예시)** | ```json<br>[<br>  {<br>    "run_id": 100,<br>    "collected_at": "2025-01-15T10:30:00",<br>    "status": "completed",<br>    "source_type": "youtube",<br>    "status_display": "완료",<br>    "source_type_display": "YouTube"<br>  },<br>  ...<br>]``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 6.5 실행단위 상세 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/integrations/api/runs/<run_id>/` |
| **설명** | 특정 실행단위의 상세 정보 조회 |
| **Request** | 없음 (URL 파라미터: `run_id`) |
| **Response (예시)** | ```json<br>{<br>  "run_id": 100,<br>  "collected_at": "2025-01-15T10:30:00",<br>  "status": "completed",<br>  "source_type": "youtube",<br>  "status_display": "완료",<br>  "source_type_display": "YouTube"<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

## 7. 인증 관련 API

### 7.1 사용자 정보 조회

| 항목 | 내용 |
|------|------|
| **Method** | GET |
| **Endpoint** | `/api/accounts/user/` |
| **설명** | 현재 로그인한 사용자 정보 조회 |
| **Request** | 없음 |
| **Response (예시)** | ```json<br>{<br>  "id": 1,<br>  "username": "user01",<br>  "email": "user01@example.com",<br>  "first_name": "",<br>  "last_name": "",<br>  "is_staff": false,<br>  "is_superuser": false<br>}``` |
| **인증 필요 여부** | 필요 (Token 인증) |

---

### 7.2 로그인

| 항목 | 내용 |
|------|------|
| **Method** | POST |
| **Endpoint** | `/api/accounts/login/` |
| **설명** | 사용자 로그인 (dj-rest-auth 사용) |
| **Request** | ```json<br>{<br>  "username": "user01",<br>  "password": "password123"<br>}``` |
| **Response (예시)** | ```json<br>{<br>  "key": "abc123def456..."<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 7.3 회원가입

| 항목 | 내용 |
|------|------|
| **Method** | POST |
| **Endpoint** | `/api/accounts/signup/` |
| **설명** | 신규 사용자 회원가입 (dj-rest-auth 사용) |
| **Request** | ```json<br>{<br>  "username": "user01",<br>  "password1": "password123",<br>  "password2": "password123"<br>}``` |
| **Response (예시)** | ```json<br>{<br>  "key": "abc123def456..."<br>}``` |
| **인증 필요 여부** | 불필요 (공개 API) |

---

### 7.4 로그아웃

| 항목 | 내용 |
|------|------|
| **Method** | POST |
| **Endpoint** | `/api/accounts/logout/` |
| **설명** | 사용자 로그아웃 (dj-rest-auth 사용) |
| **Request** | 없음 |
| **Response (예시)** | ```json<br>{<br>  "detail": "Successfully logged out."<br>}``` |
| **인증 필요 여부** | 필요 (Token 인증) |

---

## 공통 사항

### 인증 방식
- **Token 인증**: `Authorization: Token <token>` 헤더 사용
- 로그인/회원가입 시 발급된 `key` 값을 토큰으로 사용

### 에러 응답 형식
```json
{
  "detail": "에러 메시지"
}
```
또는
```json
{
  "error": "에러 메시지"
}
```

### 상태 코드
- `200`: 성공
- `201`: 생성 성공
- `204`: 삭제 성공 (내용 없음)
- `400`: 잘못된 요청
- `401`: 인증 필요
- `403`: 권한 없음
- `404`: 리소스 없음
- `500`: 서버 오류

