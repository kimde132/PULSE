# Django Fixtures 가이드

이 문서는 리팩토링된 modules 구조에서 Django fixtures를 로드하는 방법을 설명합니다.

## 디렉토리 구조

```
backend/
├── modules/
│   ├── assets/
│   │   └── fixtures/
│   │       ├── .gitkeep
│   │       └── stocks.json          # Stock, StockDaily, Industry 모델 데이터
│   └── media/
│       └── fixtures/
│           ├── .gitkeep
│           └── youtube.json         # YoutubeVideo, YoutubeComment 등 모델 데이터
```

## Fixtures 파일 위치

### Assets 모듈 (stocks 관련)
- **경로**: `backend/modules/assets/fixtures/stocks.json`
- **모델**: `Industry`, `Stock`, `StockDaily`
- **app_label**: `assets`

### Media 모듈 (youtube 관련)
- **경로**: `backend/modules/media/fixtures/youtube.json`
- **모델**: `YoutubeVideo`, `YoutubeComment`, `TossComment`, `News` 등
- **app_label**: `media`

## Loaddata 실행 방법

### 기본 실행 명령어

Django는 `INSTALLED_APPS`에 등록된 앱의 `fixtures/` 폴더를 자동으로 탐색합니다.

```bash
cd backend

# Assets (stocks) 데이터 로드
python manage.py loaddata stocks

# Media (youtube) 데이터 로드
python manage.py loaddata youtube
```

### 권장 로딩 순서

의존성 관계를 고려하여 다음 순서로 로드하는 것을 권장합니다:

```bash
# 1. Assets 먼저 (Stock 모델이 다른 모델의 FK 대상일 수 있음)
python manage.py loaddata stocks

# 2. Media 나중에 (YoutubeVideo 등이 Stock을 참조할 수 있음)
python manage.py loaddata youtube
```

### 여러 fixtures 한 번에 로드

```bash
python manage.py loaddata stocks youtube
```

### 특정 앱의 fixtures만 로드

Django는 기본적으로 모든 앱의 fixtures 폴더를 검색하지만, 명시적으로 지정할 수도 있습니다:

```bash
python manage.py loaddata stocks --app assets
python manage.py loaddata youtube --app media
```

## 리팩토링으로 인한 스키마 변경 고려사항

### 1. App Label 변경

리팩토링 전에는 `stocks` 앱이었을 가능성이 높지만, 현재는 `assets`로 변경되었습니다.

**기존 dumpdata의 경우**:
- JSON 내부의 `model` 필드가 `"model": "stocks.stock"` 형태일 수 있음
- 현재는 `"model": "assets.stock"` 형태로 변경 필요

**대응 방법**:
- JSON 파일 내부의 `model` 필드를 수동으로 변경
- 또는 아래의 변환 스크립트 사용 (필요 시)

### 2. 모델 위치 변경

- 기존: `stocks/models.py` 또는 `stocks/models/`
- 현재: `modules.assets.infra.models` (Django는 `modules/assets/models.py`를 통해 노출)

**대응 방법**:
- `models.py`가 `infra/models.py`를 re-export하므로 Django는 정상 인식
- JSON의 `model` 필드는 app_label만 중요 (예: `assets.stock`)

### 3. ForeignKey 참조 변경

기존 dumpdata에서 FK가 `stocks.stock`을 참조했다면, `assets.stock`으로 변경해야 합니다.

**예시**:
```json
// 변경 전
{
  "model": "media.youtubevideo",
  "fields": {
    "stock": 1  // 또는 "stock": ["stocks.stock", 1]
  }
}

// 변경 후 (app_label만 변경, pk는 동일)
{
  "model": "media.youtubevideo",
  "fields": {
    "stock": 1  // assets.stock을 참조 (app_label이 assets이므로)
  }
}
```

### 4. 의존성 순서

1. **Assets 먼저**: `Stock`, `Industry` 모델이 다른 모델의 FK 대상
2. **Media 나중에**: `YoutubeVideo`, `News` 등이 `Stock`을 참조

## Fixtures 변환 (필요 시)

기존 dumpdata의 app_label을 변경해야 하는 경우:

### 수동 변환
JSON 파일에서 다음 패턴을 찾아 변경:
- `"stocks.` → `"assets.`
- `"youtube.` → `"media.` (필요한 경우)

### 자동 변환 스크립트 (선택사항)

`backend/modules/assets/management/commands/fix_fixtures.py` 같은 커맨드를 만들어 사용할 수 있지만,
일반적으로는 수동 변환이 더 안전합니다.

## 문제 해결

### 에러: "No fixture named 'stocks' found"
- 파일명 확인: `stocks.json` (확장자 `.json`은 생략)
- 경로 확인: `modules/assets/fixtures/stocks.json`
- `INSTALLED_APPS`에 `modules.assets` 등록 확인

### 에러: "models.E300: Model 'stocks.Stock' not found"
- JSON 내부의 `model` 필드를 `assets.stock`으로 변경 필요

### 에러: "IntegrityError: Foreign Key constraint"
- 로딩 순서 확인: assets → media 순서로 로드
- FK 참조가 올바른지 확인

## 참고

- Django 공식 문서: [Providing initial data with fixtures](https://docs.djangoproject.com/en/stable/howto/initial-data/)
- 현재 프로젝트의 app_label 확인: `backend/modules/*/apps.py`의 `label` 필드

