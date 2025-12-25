# 프론트엔드-백엔드 DTO 정합성 복구 작업 요약

## 작업 목적

프론트엔드가 기대하는 필드명/타입/구조와 백엔드(DB/Serializer)가 불일치하여 발생하는 기능 오류를 해결하기 위해, 어댑터 패턴을 도입하여 백엔드 스키마 변경에 덜 깨지는 안정적인 구조를 구축했습니다.

---

## 주요 변경사항

### 1. 어댑터 패턴 도입
- **파일**: `frontend/src/api/adapters.js`
- **목적**: 백엔드 DTO를 프론트엔드 ViewModel로 안전하게 변환
- **효과**: 백엔드 스키마 변경 시 어댑터만 수정하면 되도록 추상화

### 2. 페이로드 빌더 도입
- **파일**: `frontend/src/api/payloads.js`
- **목적**: 프론트엔드 → 백엔드 요청 페이로드의 일관성 보장
- **효과**: 요청 형식 통일 및 유지보수성 향상

### 3. Store 코드 리팩토링
- **파일**: `frontend/src/stores/stock.js`
- **변경**: 모든 API 호출에 어댑터/페이로드 빌더 적용
- **개선**: 에러 핸들링 강화, null-safe 처리 추가

### 4. View 컴포넌트 수정
- **파일**: 
  - `frontend/src/views/PortfolioEditView.vue`
  - `frontend/src/components/account/StockSearch.vue`
  - `frontend/src/views/PortfolioView.vue`
- **변경**: 검색 결과 어댑터 적용, null-safe 처리 추가

---

## 해결된 불일치 항목

### 1. Portfolio.stock_code 필드
- **문제**: 백엔드는 `stock` (FK 값)만 제공, 프론트는 `stock_code`도 필요
- **해결**: 어댑터에서 `stock_code: item.stock` 복사

### 2. News.pubDate 필드
- **문제**: 백엔드는 `pub_date`, 프론트는 `pubDate` 사용
- **해결**: 어댑터에서 양방향 매핑 (`pub_date` ↔ `pubDate`)

### 3. YouTube 필드명 (snake_case → camelCase)
- **문제**: 백엔드는 snake_case, 프론트는 camelCase
- **해결**: 어댑터에서 변환 (`video_id` → `videoId`, `published_at` → `publishedAt`)

### 4. Stock Home 응답의 summary/industry 필드
- **문제**: 백엔드에서 제공하지 않지만 프론트에서 사용
- **해결**: 어댑터에서 기본값 설정

---

## 수정된 파일 목록

### 신규 생성
1. `frontend/src/api/adapters.js` (148줄)
2. `frontend/src/api/payloads.js` (58줄)
3. `backend/docs/dto_contract_mapping.md` (API 계약 문서)
4. `backend/docs/dto_fix_checklist.md` (체크리스트)
5. `backend/docs/dto_fix_summary.md` (본 문서)

### 수정
1. `frontend/src/stores/stock.js`
   - 어댑터 import 및 적용
   - 페이로드 빌더 사용
   - 에러 핸들링 개선

2. `frontend/src/views/PortfolioEditView.vue`
   - 검색 결과 어댑터 적용

3. `frontend/src/components/account/StockSearch.vue`
   - 검색 결과 어댑터 적용

4. `frontend/src/views/PortfolioView.vue`
   - null-safe 처리 추가

---

## 각 파일 변경 요약

### `frontend/src/stores/stock.js`
- **변경 내용**: 모든 API 응답에 어댑터 함수 적용, 요청 페이로드에 빌더 함수 사용
- **주요 수정**:
  - `fetchMarketOverview`: `adaptStockHomeResponse()` 적용
  - `getPortfolio`: `adaptPortfolioResponse()` 적용
  - `fetchStockChart`: `adaptStockChartResponse()` 적용
  - `fetchStockNews`: `adaptStockNewsResponse()` 적용
  - `fetchStockYoutube`: `adaptYoutubeResponse()` 적용
  - `addPortfolio`: `buildPortfolioAddPayload()` 사용
  - `updatePortfolio`: `buildPortfolioUpdatePayload()` 사용
  - `addWatchlist`: `buildWatchlistAddPayload()` 사용
- **효과**: 백엔드 스키마 변경 시 어댑터만 수정하면 됨

### `frontend/src/views/PortfolioEditView.vue`
- **변경 내용**: 검색 결과에 어댑터 적용
- **주요 수정**:
  - `handleSearch`: `adaptStockSearchResponse()` 적용
- **효과**: 검색 결과 필드명 일관성 보장

### `frontend/src/components/account/StockSearch.vue`
- **변경 내용**: 검색 결과에 어댑터 적용
- **주요 수정**:
  - `executeSearch`: `adaptStockSearchResponse()` 적용
- **효과**: 검색 결과 필드명 일관성 보장

### `frontend/src/views/PortfolioView.vue`
- **변경 내용**: null-safe 처리 추가
- **주요 수정**:
  - `goDetail`: `stock_code || stock || ''` fallback 추가
  - 추천 로직: `sentiment_score` null 처리 추가
- **효과**: 데이터 부족 시에도 화면이 깨지지 않음

---

## 정상 동작 확인 체크리스트

### 대표 화면 테스트
- [ ] 홈 화면: 시장 현황 로드 및 종목 목록 표시
- [ ] 종목 상세: 기본 정보, 차트, 뉴스, YouTube 표시
- [ ] 포트폴리오: 목록 로드 및 종목 정보 표시
- [ ] 포트폴리오 편집: 검색, 추가, 수정, 삭제 기능

### API 호출 확인
- [ ] GET /api/assets/home/ - 어댑터 적용 확인
- [ ] GET /api/holdings/portfolio/ - 어댑터 적용 확인
- [ ] GET /api/assets/<stock_id>/news/ - 어댑터 적용 확인
- [ ] GET /api/media/youtube/<stock_id>/ - 어댑터 적용 확인
- [ ] POST /api/holdings/portfolio/ - 페이로드 빌더 확인
- [ ] PUT /api/holdings/portfolio/<id>/ - 페이로드 빌더 확인

---

## 향후 유지보수 가이드

### 백엔드 스키마 변경 시
1. `backend/docs/dto_contract_mapping.md` 문서 업데이트
2. 해당 API의 어댑터 함수 수정 (`frontend/src/api/adapters.js`)
3. 필요 시 View 컴포넌트 수정

### 새로운 API 추가 시
1. `frontend/src/api/endpoints.js`에 엔드포인트 추가
2. `frontend/src/api/adapters.js`에 어댑터 함수 추가
3. `frontend/src/api/payloads.js`에 페이로드 빌더 추가 (필요 시)
4. Store에서 어댑터/빌더 사용

---

## 참고 문서
- `backend/docs/dto_contract_mapping.md`: API 계약 및 필드 매핑 상세 문서
- `backend/docs/dto_fix_checklist.md`: 작업 체크리스트 및 테스트 항목
- `backend/docs/api_url_mapping.md`: URL 매핑 문서 (이전 작업)

