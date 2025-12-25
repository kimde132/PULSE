# API URL 매핑 정리

## 백엔드-프론트엔드 URL 정합성 문서

### 정책
- **Trailing Slash**: 모든 URL은 trailing slash(`/`) 포함
- **Base URL**: `http://127.0.0.1:8000`
- **중앙화**: 프론트엔드의 모든 API 호출은 `frontend/src/api/endpoints.js`를 통해 관리

---

## 1. Assets API (`/api/assets/`)

| HTTP Method | 백엔드 URL | 프론트엔드 호출 | View/Function | 상태 |
|------------|-----------|----------------|---------------|------|
| GET | `/api/assets/home/` | `API_ENDPOINTS.assets.home()` | `StockHomeListView` | ✅ |
| GET | `/api/assets/search/` | `API_ENDPOINTS.assets.search()` | `stock_search` | ✅ |
| GET | `/api/assets/<stock_id>/chart/` | `API_ENDPOINTS.assets.chart(stockId)` | `StockChartDataView` | ✅ |
| GET | `/api/assets/<stock_id>/news/` | `API_ENDPOINTS.assets.news(stockId)` | `stock_news` | ✅ |
| POST | `/api/assets/watchlist/` | `API_ENDPOINTS.assets.watchlist()` | `add_watchlist` | ✅ |
| GET | `/api/assets/<stock_id>/temperature/` | `API_ENDPOINTS.assets.temperature(stockId)` | `stock_temperature_daily` | ✅ |
| GET | `/api/assets/<stock_id>/temperature/series/` | `API_ENDPOINTS.assets.temperatureSeries(stockId)` | `stock_temperature_series` | ✅ |

---

## 2. Holdings API (`/api/holdings/`)

| HTTP Method | 백엔드 URL | 프론트엔드 호출 | View/Function | 상태 |
|------------|-----------|----------------|---------------|------|
| GET | `/api/holdings/portfolio/` | `API_ENDPOINTS.holdings.portfolio()` | `portfolio_list` | ✅ |
| POST | `/api/holdings/portfolio/` | `API_ENDPOINTS.holdings.portfolio()` | `portfolio_list` | ✅ |
| PUT | `/api/holdings/portfolio/<pk>/` | `API_ENDPOINTS.holdings.portfolioDetail(id)` | `portfolio_detail` | ✅ |
| DELETE | `/api/holdings/portfolio/<pk>/` | `API_ENDPOINTS.holdings.portfolioDetail(id)` | `portfolio_detail` | ✅ |

---

## 3. Media API (`/api/media/`)

| HTTP Method | 백엔드 URL | 프론트엔드 호출 | View/Function | 상태 |
|------------|-----------|----------------|---------------|------|
| GET | `/api/media/search/` | - (미사용) | `search_news` | ⚠️ |
| GET | `/api/media/youtube/<stock_id>/` | `API_ENDPOINTS.media.youtube(stockId)` | `StockYoutubeListView` | ✅ |
| POST | `/api/media/youtube/crawl/` | - (미사용) | `start_crawling` | ⚠️ |

---

## 4. Sentiment API (`/api/sentiment/`)

| HTTP Method | 백엔드 URL | 프론트엔드 호출 | View/Function | 상태 |
|------------|-----------|----------------|---------------|------|
| GET | `/api/sentiment/temperature/` | - (미사용) | `market_temperature_summary` | ⚠️ |

---

## 5. Interventions API (`/api/report/`)

| HTTP Method | 백엔드 URL | 프론트엔드 호출 | View/Function | 상태 |
|------------|-----------|----------------|---------------|------|
| GET | `/api/report/` | - (미사용) | `PortfolioReportView` | ⚠️ |
| POST | `/api/report/` | - (미사용) | `PortfolioReportView` | ⚠️ |

---

## 6. Accounts API (`/api/accounts/`)

| HTTP Method | 백엔드 URL | 프론트엔드 호출 | View/Function | 상태 |
|------------|-----------|----------------|---------------|------|
| POST | `/api/accounts/signup/` | `API_ENDPOINTS.accounts.signup()` | `dj_rest_auth.registration` | ✅ |
| POST | `/api/accounts/login/` | `API_ENDPOINTS.accounts.login()` | `dj_rest_auth` | ✅ |
| POST | `/api/accounts/logout/` | `API_ENDPOINTS.accounts.logout()` | `dj_rest_auth` | ✅ |

---

## 변경 이력

### 2025-12-25
- ✅ `frontend/src/stores/counter.js`의 하드코딩된 URL을 `API_ENDPOINTS`로 변경
- ✅ 모든 API 호출이 `frontend/src/api/endpoints.js`를 통해 중앙 관리됨
- ✅ trailing slash 정책 통일 (모든 URL 끝에 `/` 포함)

---

## 참고 파일

- **백엔드 URL 정의**: `backend/config/urls.py`
- **프론트엔드 API 엔드포인트**: `frontend/src/api/endpoints.js`
- **프론트엔드 API 사용처**:
  - `frontend/src/stores/stock.js`
  - `frontend/src/stores/counter.js`

