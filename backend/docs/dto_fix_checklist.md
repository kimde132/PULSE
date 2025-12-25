# 프론트엔드-백엔드 DTO 정합성 복구 체크리스트

## 작업 완료 항목

### ✅ 1. 백엔드 스키마 조사
- [x] 모든 serializer 필드 확인
- [x] 모든 view 요청/응답 구조 확인
- [x] 모델 FK 관계 확인

### ✅ 2. 프론트엔드 필드 사용 조사
- [x] Store에서 사용하는 필드명 확인
- [x] View 컴포넌트에서 사용하는 필드명 확인
- [x] 하드코딩된 필드 접근 패턴 확인

### ✅ 3. 어댑터 및 페이로드 빌더 생성
- [x] `frontend/src/api/adapters.js` 생성
- [x] `frontend/src/api/payloads.js` 생성
- [x] 모든 주요 API에 대한 어댑터 함수 구현

### ✅ 4. Store 코드 수정
- [x] `frontend/src/stores/stock.js` 어댑터 적용
- [x] 에러 핸들링 개선
- [x] null-safe 처리 추가

### ✅ 5. View 컴포넌트 수정
- [x] `frontend/src/views/PortfolioEditView.vue` 어댑터 적용
- [x] `frontend/src/components/account/StockSearch.vue` 어댑터 적용
- [x] `frontend/src/views/PortfolioView.vue` null-safe 처리

---

## 테스트 체크리스트

### 1. 홈 화면 (HomeView)
- [ ] 시장 현황 로드 정상 동작
- [ ] 종목 목록 표시 (name, code, price, changePct, volume)
- [ ] Hot Stocks 섹션 표시 (score, summary)
- [ ] 에러 발생 시 에러 메시지 표시

### 2. 종목 상세 화면 (StockDetailView)
- [ ] 종목 기본 정보 표시 (name, code, price, changePct, volume, industry)
- [ ] 감정 점수 표시 (sentiment_score)
- [ ] 차트 데이터 표시 (chartData)
- [ ] 뉴스 목록 표시 (newsList - title, description, link, pubDate)
- [ ] YouTube 영상 목록 표시 (youtubeVideos - videoId, title, thumbnail, publishedAt)

### 3. 포트폴리오 화면 (PortfolioView)
- [ ] 포트폴리오 목록 로드 정상 동작
- [ ] 종목 정보 표시 (stock_name, stock_code, quantity, current_price, sector)
- [ ] 총 자산 계산 정상
- [ ] 업종별 차트 데이터 표시
- [ ] 맞춤 추천 로직 정상 (sentiment_score 기반)

### 4. 포트폴리오 편집 화면 (PortfolioEditView)
- [ ] 종목 검색 정상 동작 (searchStocks)
- [ ] 검색 결과 표시 (stock_id, stock_name, industry)
- [ ] 포트폴리오 추가 정상 (addPortfolio - stock_id, quantity)
- [ ] 포트폴리오 수정 정상 (updatePortfolio - quantity)
- [ ] 포트폴리오 삭제 정상 (deletePortfolio)
- [ ] 보유 종목 목록 표시 (stock_code, stock_name, sector)

### 5. 종목 검색 (StockSearch 컴포넌트)
- [ ] 검색 결과 표시 정상
- [ ] 종목 선택 및 추가 정상

---

## 주요 수정 파일 목록

### 신규 생성 파일
1. `frontend/src/api/adapters.js`
   - 모든 API 응답 어댑터 함수
   - 백엔드 DTO → 프론트엔드 ViewModel 변환

2. `frontend/src/api/payloads.js`
   - 모든 API 요청 페이로드 빌더
   - 일관된 요청 형식 보장

3. `backend/docs/dto_contract_mapping.md`
   - API 계약 문서
   - 필드 매핑 정리

4. `backend/docs/dto_fix_checklist.md`
   - 작업 체크리스트 (본 문서)

### 수정된 파일
1. `frontend/src/stores/stock.js`
   - 모든 API 호출에 어댑터 적용
   - 페이로드 빌더 사용
   - 에러 핸들링 개선

2. `frontend/src/views/PortfolioEditView.vue`
   - 검색 결과 어댑터 적용

3. `frontend/src/components/account/StockSearch.vue`
   - 검색 결과 어댑터 적용

4. `frontend/src/views/PortfolioView.vue`
   - null-safe 처리 추가

---

## 검증 방법

### 1. 브라우저 콘솔 확인
```javascript
// 개발자 도구 콘솔에서 확인
// 1. API 호출 성공 여부
// 2. 에러 메시지 확인
// 3. 응답 데이터 구조 확인
```

### 2. Network 탭 확인
- API 요청/응답 구조 확인
- 필드명 일치 여부 확인

### 3. Vue DevTools 확인
- Store state 값 확인
- 컴포넌트 props 확인

---

## 알려진 제한사항

1. **Stock Home 응답의 summary/industry 필드**
   - 백엔드에서 제공하지 않음
   - 어댑터에서 기본값 설정 (향후 백엔드에서 제공 시 업데이트 필요)

2. **Portfolio.stock_code 필드**
   - 백엔드 `stock` 필드를 `stock_code`로 복사하여 사용
   - 원본 `stock` 필드도 유지 (하위 호환성)

3. **News.pubDate 필드**
   - 백엔드는 `pub_date`, 프론트는 `pubDate` 사용
   - 양방향 매핑으로 처리 (둘 다 사용 가능)

---

## 향후 개선 사항

1. **TypeScript 도입**
   - 어댑터 함수에 타입 정의
   - 컴파일 타임 타입 체크

2. **Unit Test 추가**
   - 어댑터 함수 단위 테스트
   - 페이로드 빌더 단위 테스트

3. **API 스키마 문서 자동화**
   - OpenAPI/Swagger 스펙 기반 문서 생성
   - 어댑터 코드 자동 생성 검토

