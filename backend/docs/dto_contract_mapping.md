# 프론트엔드-백엔드 DTO 정합성 문서

## 개요

이 문서는 백엔드 API 응답 스키마와 프론트엔드에서 기대하는 데이터 형식 간의 매핑을 정의합니다.
백엔드 스키마 변경에 대응하기 위해 어댑터 패턴을 도입하여 안정적인 데이터 변환을 제공합니다.

---

## 1. Accounts API

### 1.1 POST /api/accounts/login/
- **Request**: `{ username, password }`
- **Response**: `{ key: "token_string" }`
- **프론트엔드 사용**: `res.data.key` → `counter.js`에서 토큰 저장
- **상태**: ✅ 일치 (어댑터 불필요)

### 1.2 POST /api/accounts/signup/
- **Request**: `{ username, email, password1, password2 }`
- **Response**: `{ key: "token_string" }`
- **프론트엔드 사용**: `res.data.key` → `counter.js`에서 토큰 저장
- **상태**: ✅ 일치 (어댑터 불필요)

---

## 2. Assets API

### 2.1 GET /api/assets/home/
- **Response Schema** (StockHomeSerializer):
  ```json
  [
    {
      "stock_id": "005930",
      "stock_name": "삼성전자",
      "price": 72000,
      "change_rate": 1.23,
      "volume": 12345678,
      "trend": [70000, 71000, 72000],
      "sentiment_score": 65
    }
  ]
  ```
- **프론트엔드 기대 형식** (marketRows):
  ```javascript
  {
    name: "삼성전자",           // stock_name
    code: "005930",            // stock_id
    price: 72000,              // price
    changePct: 1.23,           // change_rate
    volume: 12345678,          // volume
    trend: [...],              // trend
    sentiment_score: 65,       // sentiment_score
    sentiment: 50,             // legacy (deprecated)
    summary: "...",            // 백엔드에서 제공 안 함 (기본값)
    industry: "..."            // 백엔드에서 제공 안 함 (기본값)
  }
  ```
- **어댑터**: `adaptStockHomeResponse()` ✅
- **변환 매핑**: 
  - `stock_name` → `name`
  - `stock_id` → `code`
  - `change_rate` → `changePct`
  - `summary`, `industry` → 기본값 설정

### 2.2 GET /api/assets/search/?q=<keyword>
- **Response Schema** (StockSerializer):
  ```json
  [
    {
      "stock_id": "005930",
      "stock_name": "삼성전자",
      "market_cap": 429000000000000,
      "industry": "반도체",
      "current_price": 72000,
      "change_rate": 1.23,
      "sentiment_score": 65
    }
  ]
  ```
- **프론트엔드 기대**: 원본 필드명 유지
- **어댑터**: `adaptStockSearchResponse()` ✅ (필드명 일치, 기본값 처리만)

### 2.3 GET /api/assets/<stock_id>/chart/
- **Response Schema** (StockDailyChartSerializer):
  ```json
  [
    { "date": "2025-01-01", "close_price": 72000 },
    { "date": "2025-01-02", "close_price": 73000 }
  ]
  ```
- **프론트엔드 기대**: 동일 구조
- **어댑터**: `adaptStockChartResponse()` ✅ (순서만 reverse)

### 2.4 GET /api/assets/<stock_id>/news/
- **Response Schema**:
  ```json
  {
    "stock_id": "005930",
    "keyword": "삼성전자",
    "count": 10,
    "items": [
      {
        "title": "삼성전자 실적 발표...",
        "description": "...",
        "link": "https://...",
        "pub_date": "2025-01-01T10:00:00Z"
      }
    ]
  }
  ```
- **프론트엔드 기대** (newsList):
  ```javascript
  {
    title: "...",
    description: "...",
    link: "...",
    url: "...",              // link와 동일 (legacy 호환성)
    pub_date: "...",         // 원본
    pubDate: "..."           // camelCase 변환
  }
  ```
- **어댑터**: `adaptStockNewsResponse()` ✅
- **변환 매핑**: `pub_date` → `pubDate` (양방향 호환)

### 2.5 POST /api/assets/watchlist/
- **Request**: `{ stock_id: "005930" }`
- **Response**: `{ message: "..." }`
- **프론트엔드 사용**: 페이로드 빌더 `buildWatchlistAddPayload()` ✅
- **상태**: ✅ 일치

---

## 3. Holdings API

### 3.1 GET /api/holdings/portfolio/
- **Response Schema** (PortfolioSerializer):
  ```json
  [
    {
      "id": 1,
      "stock": "005930",              // FK 값 (종목 코드 문자열)
      "stock_name": "삼성전자",
      "quantity": 10,
      "current_price": 72000,
      "sector": "반도체"
    }
  ]
  ```
- **프론트엔드 기대 형식**:
  ```javascript
  {
    id: 1,
    stock: "005930",                  // 원본 유지
    stock_code: "005930",             // stock과 동일 (추가 필드)
    stock_name: "삼성전자",
    quantity: 10,
    current_price: 72000,
    price: 72000,                     // legacy 호환성
    sector: "반도체"
  }
  ```
- **어댑터**: `adaptPortfolioResponse()` ✅
- **변환 매핑**: `stock` → `stock_code` (복사)

### 3.2 POST /api/holdings/portfolio/
- **Request**: `{ stock_id: "005930", quantity: 10 }`
- **Response**: `{ message: "..." }`
- **프론트엔드 사용**: 페이로드 빌더 `buildPortfolioAddPayload()` ✅
- **상태**: ✅ 일치

### 3.3 PUT /api/holdings/portfolio/<id>/
- **Request**: `{ quantity: 10 }`
- **Response**: `{ message: "수량이 수정되었습니다." }`
- **프론트엔드 사용**: 페이로드 빌더 `buildPortfolioUpdatePayload()` ✅
- **상태**: ✅ 일치

### 3.4 DELETE /api/holdings/portfolio/<id>/
- **Response**: `204 No Content`
- **상태**: ✅ 일치

---

## 4. Media API

### 4.1 GET /api/media/youtube/<stock_id>/
- **Response Schema** (YoutubeVideoSerializer):
  ```json
  [
    {
      "video_id": "abc123",
      "title": "삼성전자 분석",
      "url": "https://youtube.com/...",
      "thumbnail": "https://...",
      "published_at": "2025-01-01T10:00:00Z"
    }
  ]
  ```
- **프론트엔드 기대 형식** (camelCase):
  ```javascript
  {
    videoId: "abc123",                // video_id
    video_id: "abc123",               // 원본도 유지
    title: "...",
    url: "...",
    thumbnail: "...",
    publishedAt: "...",               // published_at
    published_at: "..."               // 원본도 유지
  }
  ```
- **어댑터**: `adaptYoutubeResponse()` ✅
- **변환 매핑**: 
  - `video_id` → `videoId`
  - `published_at` → `publishedAt`
  - 원본 필드명도 유지 (양방향 호환)

---

## 5. 주요 불일치 항목 및 해결책

### 5.1 Portfolio.stock_code 필드
- **문제**: 백엔드는 `stock` (FK 값)만 제공, 프론트는 `stock_code`도 필요
- **해결**: 어댑터에서 `stock_code: item.stock` 복사

### 5.2 News.pubDate 필드
- **문제**: 백엔드는 `pub_date`, 프론트는 `pubDate` 사용
- **해결**: 어댑터에서 양방향 매핑 (`pub_date` ↔ `pubDate`)

### 5.3 YouTube 필드명 (snake_case → camelCase)
- **문제**: 백엔드는 snake_case, 프론트는 camelCase
- **해결**: 어댑터에서 변환, 원본도 유지

### 5.4 Stock Home 응답의 summary/industry 필드
- **문제**: 백엔드에서 제공하지 않지만 프론트에서 사용
- **해결**: 어댑터에서 기본값 설정

---

## 6. 파일 구조

### 6.1 어댑터 파일
- **위치**: `frontend/src/api/adapters.js`
- **역할**: 백엔드 DTO → 프론트엔드 ViewModel 변환
- **함수 목록**:
  - `adaptStockHomeResponse()`
  - `adaptPortfolioResponse()`
  - `adaptStockSearchResponse()`
  - `adaptStockChartResponse()`
  - `adaptStockNewsResponse()`
  - `adaptYoutubeResponse()`

### 6.2 페이로드 빌더 파일
- **위치**: `frontend/src/api/payloads.js`
- **역할**: 프론트엔드 → 백엔드 요청 페이로드 생성
- **함수 목록**:
  - `buildPortfolioAddPayload()`
  - `buildPortfolioUpdatePayload()`
  - `buildWatchlistAddPayload()`
  - `buildStockSearchParams()`
  - `buildNewsSearchParams()`

### 6.3 엔드포인트 파일
- **위치**: `frontend/src/api/endpoints.js`
- **역할**: API URL 중앙 관리

---

## 7. 사용 가이드

### 7.1 Store에서 어댑터 사용
```javascript
import { adaptStockHomeResponse } from '@/api/adapters'

const fetchMarketOverview = async () => {
  const res = await axios.get(API_ENDPOINTS.assets.home())
  marketRows.value = adaptStockHomeResponse(res.data)
}
```

### 7.2 페이로드 빌더 사용
```javascript
import { buildPortfolioAddPayload } from '@/api/payloads'

await axios.post(API_ENDPOINTS.holdings.portfolio(), 
  buildPortfolioAddPayload(stockId, quantity)
)
```

---

## 8. 변경 이력

- **2025-12-25**: 초기 어댑터 패턴 도입
  - 모든 API 응답 어댑터 생성
  - 페이로드 빌더 생성
  - Store 및 View 컴포넌트에 적용

