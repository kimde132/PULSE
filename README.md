# Pulse - 주식 시장 감정 분석 플랫폼

## 📋 명세서
[Notion 명세서](https://www.notion.so/booging/2a41932324d38090893fe943c12fc339)

---

## 🚀 시작하기

### 필수 요구사항

- **Python**: 3.11 이상
- **Node.js**: 20.19.0 이상 또는 22.12.0 이상
- **Django**: 5.2.9
- **Vue.js**: 3.5.25

---

## 📦 설치 및 환경 설정

### 1. 저장소 클론

```bash
git clone <repository-url>
cd final-pjt
```

### 2. Backend 설정

#### 2.1 Python 가상환경 생성 및 활성화

```bash
cd backend

# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 2.2 Python 패키지 설치

```bash
pip install -r requirements.txt
```

#### 2.3 환경 변수 설정

`backend` 폴더에 `.env` 파일을 생성하고 다음 내용을 추가하세요:

```env
# LLM API 설정 (SSAFY GMS API)
LLM_API_URL=https://gms.ssafy.io/gmsapi/
LLM_API_KEY=your_llm_api_key_here

# 네이버 뉴스 API
NAVER_CLIENT_ID=your_naver_client_id
NAVER_CLIENT_SECRET=your_naver_client_secret

# YouTube API (선택사항)
YOUTUBE_API_KEY=your_youtube_api_key
```

> **참고**: 
> - `LLM_API_URL`과 `LLM_API_KEY`는 SSAFY GMS API를 사용하는 경우 필요합니다.
> - 네이버 뉴스 API 키는 [네이버 개발자 센터](https://developers.naver.com/)에서 발급받을 수 있습니다.
> - YouTube API 키는 [Google Cloud Console](https://console.cloud.google.com/)에서 발급받을 수 있습니다.

#### 2.4 데이터베이스 마이그레이션

```bash
python manage.py migrate
```

#### 2.5 초기 데이터 로드 (선택사항)

```bash
python manage.py loaddata stocks/fixtures/stocks.json
```

#### 2.6 개발 서버 실행

```bash
python manage.py runserver
```

Backend 서버가 `http://127.0.0.1:8000`에서 실행됩니다.

---

### 3. Frontend 설정

#### 3.1 Node.js 패키지 설치

```bash
cd frontend
npm install
```

#### 3.2 환경 변수 설정 (선택사항)

`frontend` 폴더에 `.env` 파일을 생성하고 API URL을 설정할 수 있습니다:

```env
VITE_API_URL=http://127.0.0.1:8000
```

#### 3.3 개발 서버 실행

```bash
npm run dev
```

Frontend 서버가 `http://localhost:5173`에서 실행됩니다.

#### 3.4 프로덕션 빌드

```bash
npm run build
```

빌드된 파일은 `frontend/dist` 폴더에 생성됩니다.

---

## 🗄️ 데이터베이스

### 초기 데이터베이스 생성

```bash
cd backend
python manage.py makemigrations
python manage.py migrate
```

### 관리자 계정 생성

```bash
python manage.py createsuperuser
```

---

## 🔧 주요 기능

### Backend API

- **주식 시장 현황 조회**: `/api/stocks/home/`
- **종목 상세 정보**: `/api/stocks/<stock_id>/chart/`
- **포트폴리오 관리**: `/api/stocks/portfolio/`
- **AI 포트폴리오 분석**: `/api/portfolio/analyze/`
- **시장 온도 조회**: `/api/market/temperature/`
- **뉴스 검색**: `/api/news/search/`
- **YouTube 영상 조회**: `/api/youtube/<stock_id>/`

자세한 API 명세는 `sample/API_SPECIFICATION.md`를 참고하세요.

### Frontend

- **홈**: 시장 현황 및 핫 종목 조회
- **포트폴리오**: 보유 종목 관리 및 AI 분석
- **종목 상세**: 종목별 상세 정보 및 감정 분석
- **관리자**: 데이터 수집 관리 (관리자 권한 필요)

---

## 📁 프로젝트 구조

```
final-pjt/
├── backend/                 # Django Backend
│   ├── accounts/           # 사용자 인증
│   ├── stocks/             # 주식 데이터
│   ├── portfolio/          # 포트폴리오 관리
│   ├── market_temperature/  # 시장 온도 분석
│   ├── integrations/       # 외부 API 연동 (YouTube, 뉴스)
│   ├── config/             # Django 설정
│   └── requirements.txt    # Python 패키지 목록
│
├── frontend/               # Vue.js Frontend
│   ├── src/
│   │   ├── components/     # Vue 컴포넌트
│   │   ├── views/          # 페이지 뷰
│   │   ├── stores/          # Pinia 상태 관리
│   │   └── router/          # Vue Router
│   └── package.json        # Node.js 패키지 목록
│
└── sample/                 # 문서 및 와이어프레임
    └── API_SPECIFICATION.md
```

---

## 🛠️ 개발 도구

### Backend

- **Django REST Framework**: RESTful API 개발
- **dj-rest-auth**: 인증 시스템
- **python-dotenv**: 환경 변수 관리
- **transformers**: ML 모델 (시장 온도 분석)
- **selenium**: 웹 크롤링

### Frontend

- **Vue 3**: 프론트엔드 프레임워크
- **Pinia**: 상태 관리
- **Vue Router**: 라우팅
- **Axios**: HTTP 클라이언트
- **Chart.js**: 차트 시각화
- **Tailwind CSS**: 스타일링

---

## 🔐 인증

### 토큰 인증

대부분의 API는 토큰 인증을 사용합니다. 로그인 후 받은 토큰을 헤더에 포함해야 합니다:

```
Authorization: Token <your_token>
```

### 로그인/회원가입

- **로그인**: `POST /api/accounts/login/`
- **회원가입**: `POST /api/accounts/signup/`
- **로그아웃**: `POST /api/accounts/logout/`

---

## 🐛 문제 해결

### Backend 문제

1. **마이그레이션 오류**: `python manage.py migrate --run-syncdb`
2. **패키지 설치 오류**: 가상환경이 활성화되어 있는지 확인
3. **환경 변수 오류**: `.env` 파일이 `backend` 폴더에 있는지 확인

### Frontend 문제

1. **포트 충돌**: `vite.config.js`에서 포트 변경
2. **API 연결 오류**: `VITE_API_URL` 환경 변수 확인
3. **빌드 오류**: `node_modules` 삭제 후 `npm install` 재실행

---

## 📝 라이선스

이 프로젝트는 교육 목적으로 개발되었습니다.

---

## 👥 팀

SSAFY 프로젝트 팀

---

## 📞 문의

프로젝트 관련 문의사항이 있으시면 이슈를 등록해주세요.
