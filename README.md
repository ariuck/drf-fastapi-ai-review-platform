# AI Review Platform — Django REST + FastAPI

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?style=flat-square&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-3.18-A30000?style=flat-square&logo=django&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-AI_Server-009688?style=flat-square&logo=fastapi&logoColor=white)
![Tests](https://img.shields.io/badge/API_tests-24-brightgreen?style=flat-square)

> [포트폴리오 홈](https://github.com/ariuck) · 같은 DRF ↔ FastAPI 분리 구조를 완성해 배포한 서비스: [vision_action_platform](https://github.com/ariuck/vision_action_platform) · 감정분석 모델 서빙: [fastapi_sentiment](https://github.com/ariuck/fastapi_sentiment)

**목차** — [시스템 구조](#시스템-구조) · [요청 파이프라인](#요청-처리-파이프라인) · [데이터 모델](#데이터-모델) · [API](#api) · [구현 포인트](#구현-포인트) · [테스트](#테스트) · [실행](#실행)

상품 리뷰 서비스 API를 Django REST Framework로 구현하고, 리뷰 감정 분석은 별도의 FastAPI AI 서버로 분리하는 구조의 백엔드 프로젝트입니다.
서비스 서버(CRUD · 인증 · 데이터 관리)와 AI 서버(모델 추론)를 나눠 각각 독립적으로 배포 · 확장할 수 있도록 설계했습니다.

- **현재 구현**: 사용자 · 상품 · 리뷰 · 리뷰 상호작용(좋아요 · 북마크 · 댓글 · 신고) REST API, 상품 목록 페이지네이션, AI 분석 요청 게이트웨이, API 테스트 24개
- **진행 예정**: JWT 인증, FastAPI 감정 분석 서버 연동, PostgreSQL 전환, Celery · Redis 비동기 처리, Docker 구성

## 시스템 구조

```mermaid
flowchart LR
    client([Client<br/>Web · Insomnia · curl])

    subgraph django["Service Server — Django REST Framework"]
        direction TB
        router[URL Router<br/>DefaultRouter]
        accounts[accounts<br/>사용자 조회]
        products[products<br/>상품 CRUD + 페이지네이션]
        reviews[reviews<br/>리뷰 CRUD + 이미지 · AI 결과]
        interactions[interactions<br/>좋아요 · 북마크 · 댓글 · 신고]
        gateway[ai_gateway<br/>감정 분석 요청]
        router --> accounts & products & reviews & interactions & gateway
    end

    db[(SQLite<br/>→ PostgreSQL)]
    ai[FastAPI AI Server<br/>감정 분석 모델]

    client -- HTTP / JSON --> router
    accounts & products & reviews & interactions --> db
    gateway -. 분석 요청 .-> ai
    ai -. sentiment · confidence · keywords .-> reviews

    classDef planned stroke-dasharray: 5 5,stroke:#888
    class ai planned
```

점선은 다음 단계에서 연결할 부분입니다.

## 요청 처리 파이프라인

```mermaid
flowchart TB
    req[HTTP Request] --> url[URL Router]
    url --> vs[ViewSet<br/>list · retrieve · create · update · destroy]
    vs --> ser_in[Serializer<br/>입력 검증]
    ser_in -- invalid --> e400[400 Bad Request]
    ser_in -- valid --> orm[Django ORM]
    orm --> db[(Database)]
    orm -- 없는 id --> e404[404 Not Found]
    db --> page[Pagination<br/>상품 목록]
    page --> ser_out[Serializer<br/>JSON 변환 · nested]
    db --> ser_out
    ser_out --> res[Response<br/>200 · 201 · 204]
```

## 데이터 모델

```mermaid
erDiagram
    USER ||--o{ REVIEW : writes
    PRODUCT ||--o{ REVIEW : has
    REVIEW ||--o{ REVIEW_IMAGE : has
    REVIEW ||--o| REVIEW_AI : "analyzed as"
    REVIEW ||--o{ REVIEW_LIKE : receives
    REVIEW ||--o{ REVIEW_BOOKMARK : receives
    REVIEW ||--o{ REVIEW_COMMENT : receives
    REVIEW ||--o{ REVIEW_REPORT : receives
    USER ||--o{ REVIEW_LIKE : gives

    USER {
        int id PK
        string username
        string email
        datetime created_at
    }
    PRODUCT {
        int id PK
        string name
        decimal price
        image image
    }
    REVIEW {
        int id PK
        int user_id FK
        int product_id FK
        text content
        int rating
        bool is_public
    }
    REVIEW_AI {
        int review_id FK "unique"
        string sentiment
        float confidence
        json keywords
    }
    REVIEW_LIKE {
        int user_id FK "unique(user, review)"
        int review_id FK
    }
```

- **ReviewAI를 1:1로 분리**: AI 분석 결과는 리뷰 작성과 별도 시점에 비동기로 저장되므로 Review 테이블과 분리
- **ReviewImage를 1:N으로 분리**: 리뷰 하나에 여러 이미지 업로드
- **좋아요 중복 방지**: `unique(user, review)` 제약 → API에서 400 응답
- **CASCADE 삭제**: 상품 · 리뷰 삭제 시 연관 데이터 정리

## API

| Method | Endpoint | 설명 |
|---|---|---|
| GET | `/accounts/users/` · `/accounts/users/{id}/` | 사용자 목록 · 상세 (비밀번호 미노출) |
| GET · POST | `/products/` | 상품 목록(페이지네이션) · 생성 |
| GET · PUT · DELETE | `/products/{id}/` | 상품 상세 · 수정 · 삭제 |
| GET · POST | `/reviews/` | 리뷰 목록 · 생성 (이미지 · AI 결과 nested 포함) |
| GET · PUT · DELETE | `/reviews/{id}/` | 리뷰 상세 · 수정 · 삭제 |
| GET · POST | `/interactions/{likes, bookmarks, comments, reports}/` | 리뷰 상호작용 목록 · 생성 |
| POST | `/ai/sentiment/` | 감정 분석 요청 (요청 형식 검증, AI 서버 연동 예정) |

### 상품 목록 페이지네이션

`?page=N` (기본 3개씩), `?page_size=M` (최대 50) · 최신순 · 범위 밖 페이지는 404

```http
GET /products/?page=1
```
```json
{
  "count": 5,
  "next": "http://127.0.0.1:8000/products/?page=2",
  "previous": null,
  "results": [
    {"id": 5, "name": "상품 5", "description": "상품 설명 5", "price": "50000.00", "image": null, "created_at": "..."},
    {"id": 4, "name": "상품 4", "...": "..."},
    {"id": 3, "name": "상품 3", "...": "..."}
  ]
}
```

## 구현 포인트

- **ViewSet + 명시적 Serializer**: 메서드별 흐름(조회 → 검증 → 저장 → 응답)이 코드에 드러나도록 `ViewSet`으로 작성하고, 상태 코드를 REST 규칙에 맞춤 (생성 201, 검증 실패 400, 없음 404, 삭제 204)
- **N+1 쿼리 방지**: 리뷰 조회 시 `select_related("ai_result")` + `prefetch_related("images")`
- **페이지네이션 분리**: `products/paginations.py`에 `count / next / previous / results` 응답 형식을 정의해 재사용
- **상호작용 API 공통화**: 좋아요 · 북마크 · 댓글 · 신고를 공통 `ListCreateViewSet`에 model · serializer만 지정해 구현
- **민감 정보 보호**: 사용자 응답 필드를 `id · username · email · created_at`로 제한, `SECRET_KEY`는 `.env`로 분리

## 테스트

```bash
python manage.py test apps
```

24개 테스트 — 상품 CRUD · 페이지네이션(페이지 크기 · 최대값 · 범위 밖 404), 리뷰 nested 응답 · 1:1 제약 · CASCADE, 상호작용 생성 · 좋아요 중복 400 · 필수값 검증, 사용자 응답의 비밀번호 미노출, AI 게이트웨이 요청 검증

## 기술 스택

Python 3.12 · Django 6.1 · Django REST Framework 3.18 · SQLite (PostgreSQL 전환 예정) · django-environ · FastAPI (AI 서버, 예정)

## 실행

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # SECRET_KEY 값 입력
python manage.py migrate
python manage.py test apps
python manage.py runserver
```

## 구조

```
backend/
├── mysite/            settings · urls
└── apps/
    ├── accounts/      Custom User, 사용자 조회 API
    ├── products/      상품 모델 · CRUD API · paginations.py
    ├── reviews/       리뷰 · 리뷰 이미지 · AI 분석 결과 모델, nested serializer
    ├── interactions/  좋아요 · 북마크 · 댓글 · 신고
    └── ai_gateway/    AI 서버 연동 게이트웨이 (APIView)
ai-server/             FastAPI 감정 분석 서버 (예정)
```
