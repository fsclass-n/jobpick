<div align="center">

# jobpick

**공고를 넘기고, 합격을 고르다** — 채용 공고 수집부터 역량 갭 분석, 자소서·면접 준비까지 하나의 여정으로 잇는 커리어 컨설팅 플랫폼

[![CI](https://github.com/fsclass-n/jobpick/actions/workflows/deploy.yml/badge.svg)](https://github.com/fsclass-n/jobpick/actions/workflows/deploy.yml)
![Repo size](https://img.shields.io/github/repo-size/fsclass-n/jobpick)
[![Issues](https://img.shields.io/github/issues/fsclass-n/jobpick)](https://github.com/fsclass-n/jobpick/issues)
![License](https://img.shields.io/badge/license-not%20specified-lightgrey)
![Status](https://img.shields.io/badge/status-prototype-orange)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2-D71F00)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
![Tailwind](https://img.shields.io/badge/Tailwind-v4-06B6D4?logo=tailwindcss&logoColor=white)
![MySQL/TiDB](https://img.shields.io/badge/DB-SQLite%20%7C%20MySQL%2FTiDB-4479A1?logo=mysql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)

[**10분 시연 영상 · 온라인 발표 보기**](https://fsclass-n.github.io/jobpick/#video)

</div>

> **구현 범위 안내** — 구현됨: 공식 API 수집 어댑터 6종(관리자 수동 실행), 정규화·중복 제거·upsert, 규칙 기반 적합도/갭 계산, 3단계 권한 모델. **미구현(스텁/로드맵)**: Gemini 기반 자소서 수정 제안·면접 평가, 수집 스케줄러, 자동화 테스트. 데모 화면의 일부 공고·관리자 통계는 샘플입니다.

## 1. 문제 정의

| 기존 구직 서비스의 한계 | jobpick의 접근 |
| --- | --- |
| 공고가 포털·공공기관에 흩어져 있고 필드·형식이 제각각이다 | 공식 오픈 API 6종을 공통 스키마로 정규화하고 `external_id`로 식별 |
| "내가 이 공고에 맞는가"를 직관으로 판단해야 한다 | 요구 역량과 보유 역량의 교집합으로 **적합도와 합격선(80)까지의 거리**를 계산 |
| 부족한 역량을 알아도 다음 행동이 이어지지 않는다 | 선택한 공고들의 요구 역량을 집계해 **부족 역량 우선순위**를 제시 |
| 공고 탐색, 자소서, 면접 준비 도구가 분리돼 있다 | Match → Gap → Rewrite → Rehearse → Journey를 한 여정으로 연결하고 **Pick Score**로 통합 |

**Pick Score** = `적합도 × 0.5 + 역량 커버리지 × 0.3 + 면접 준비도 × 0.2` (프런트 상태에서 계산). 합격 확률이 아니라 준비 진행도를 보여 주는 설명 가능한 지표이며, 가중치는 샘플 데이터로 정한 초기값입니다.

## 2. Architecture & Data Pipeline

```mermaid
flowchart LR
    A[관리자 수동 실행<br/>POST /api/admin/collect] --> B[소스별 어댑터 6종<br/>사람인 · 워크넷 · HRD-Net<br/>나라일터 · 서울 · 경기]
    B -->|소스 단위 try/except<br/>키 없으면 건너뜀| C[정규화<br/>직무 필터 · 지역 · 마감일 · 기술 키워드]
    C --> D[배치 dedupe<br/>external_id]
    D --> E[(DB upsert<br/>SQLite / MySQL·TiDB)]
    E --> F[FastAPI<br/>/api/jobs · /api/gap]
    F --> G[React SPA<br/>Match → Gap → Rewrite → Rehearse → Journey]
    F -.스텁.-> H[/api/rewrite · /api/interview/score<br/>Gemini 연동 예정/]
```

```text
 TRIGGER            COLLECT                NORMALIZE               STORE               SERVE                CLIENT
 ───────            ───────                ─────────               ─────               ─────                ──────
 관리자 버튼  ──►  6개 공식 API 어댑터 ──► 직무(DEV/NEG 정규식)  ──► external_id   ──►  FastAPI         ──►  React 19 SPA
 (수동)            JSON / XML            지역·마감일 파싱           배치 dedupe         fit·distance          스와이프 덱
                   httpx, timeout 30s    기술 키워드 추출(≤10)      → 조회 후          부족 역량 집계        Pick Score
                   소스별 예외 격리      공통 Job 스키마            insert / update    JWT 3단 권한          관리자 콘솔
```

| 단계 | 입력 → 출력 | 트리거 / 비고 |
| --- | --- | --- |
| Collect | 기관별 JSON·XML → 소스별 후보 목록 | 관리자 수동 실행. **스케줄러 없음**. 키가 없는 소스는 "미설정"으로 건너뜀 |
| Normalize | 원본 필드 → `company/title/region/career/deadline/skills/url/external_id` | 개발직 정규식 필터, 지역·마감일 정규화, 기술어 사전 기반 키워드 추출 |
| Dedupe | 전체 후보 → `external_id` 유일 목록 | `saramin:`·`worknet:`·`hrd:`·`narajater:`·`seoul:`·`jobaba:` 접두 식별자 |
| Store | 목록 → `jobs` 테이블 | `external_id`로 조회해 있으면 갱신, 없으면 삽입. 응답에 `added/updated/total/sources` 반환 |
| Serve | DB → API 응답 | 요청 시점에 `fit`, `distance`, 갭을 계산 (사전 계산·캐시 없음) |

## 3. Key Technical Challenges & Solutions

각 항목은 **문제 → 대안과 트레이드오프 → 최종 해결 → 결과** 순서이며, 측정하지 않은 수치는 쓰지 않았습니다.

### 3.1 이질적인 외부 데이터의 수집·정규화·부분 실패 처리

- **문제**: 인증 방식(쿼리 `serviceKey` / 헤더 키 / 서비스 키), 응답 형식(JSON·XML), 오류 코드 체계가 기관마다 달랐고, 개인 신청이 불가한 API도 있었습니다(고용24 채용정보 목록 API).
- **대안과 트레이드오프**: (a) 포털 크롤링은 약관·robots.txt 위반 위험과 구조 변경 취약성이 커서 제외 (b) 단일 파서에 분기 추가는 소스 추가 시 결합도가 커짐 → **소스별 어댑터 함수 + 공통 스키마**를 택했습니다. 대신 어댑터가 늘수록 필드 매핑을 각각 유지해야 합니다.
- **해결**: 어댑터마다 `try/except`로 격리해 한 소스가 실패해도 나머지는 진행하고, 소스별 결과 메시지(성공 건수/오류/미설정)를 응답으로 돌려줍니다. 개발직 비율이 낮은 소스는 스캔 범위를 넓히고(나라일터 지역당 2,000건, 서울 5,000건, 경기 6,000건) 정규식으로 거릅니다. 오탐이 잦은 "개발" 키워드는 복합 패턴과 제외 패턴(NEG)으로 한정했습니다.
- **결과**: 키가 없거나 장애인 소스가 있어도 수집이 중단되지 않고 원인이 UI에 표시됩니다. `[직접 수치 기입: 소스별 성공률·수집 건수 — 현재 미측정]`
- **한계**: 정규식 필터는 재현율과 정밀도를 측정하지 않았고, 전체 소스를 순차 호출해 수집 시간이 소스 응답에 비례합니다. Rate limit 대응(백오프)·병렬화는 미구현입니다.

### 3.2 재수집에도 안정적인 중복 제거와 동기화 (멱등성)

- **문제**: 같은 공고가 반복 실행과 여러 소스에서 다시 들어옵니다.
- **대안과 트레이드오프**: 제목·회사 해시만으로 모든 소스를 병합하면 서로 다른 공고가 합쳐질 위험이 있어, **출처 접두 + 원본 식별자(없으면 `회사|제목|등록일` 해시)**를 `external_id`로 쓰고 DB에 unique 제약을 두었습니다. 대신 서로 다른 출처의 동일 공고는 별개 행으로 남습니다.
- **해결**: 배치 내 dedupe → `external_id` 조회 후 update/insert. 같은 수집을 반복해도 행 수가 수렴합니다.
- **한계**: 현재 upsert는 행마다 조회하는 방식이라 대량 입력 시 N+1 쿼리입니다. 개선안은 bulk upsert(`INSERT ... ON DUPLICATE KEY UPDATE`)이며 아직 적용하지 않았습니다. 동시에 두 관리자가 수집을 실행하는 경우의 경합도 unique 제약에 의존합니다.

### 3.3 추천·진단 로직의 설명 가능성

- **문제**: "왜 이 공고가 맞는가"를 근거 없이 점수만 보여 주면 신뢰하기 어렵습니다.
- **대안과 트레이드오프**: 임베딩/LLM 기반 매칭은 의미 유사도에 강하지만 비용·지연·할루시네이션 제어가 필요합니다. 초기 버전은 **요구 역량 ∩ 보유 역량 비율**이라는 결정적·검증 가능한 규칙을 택했습니다. 대신 동의어/문맥 이해가 약합니다.
- **해결**: `fit = |요구 ∩ 보유| / |요구|`, `distance = 80 − fit`. 갭은 선택한 공고의 요구 역량을 빈도순으로 집계해 "무엇을 몇 개 공고에서 요구하는지"를 근거로 보여 줍니다. Rewrite·Rehearse는 API 계약(`stub: true`)을 먼저 확정해 Gemini를 붙일 때 프런트 변경을 최소화했습니다.
- **한계(정직한 고지)**: 서버 `/api/jobs`는 고정된 샘플 보유 역량 목록으로 fit을 계산하고, 프런트 Pick Score는 별도 상태 기반 계산입니다. 두 계산을 하나로 통합하고 사용자 프로필을 저장하는 것이 다음 과제입니다. 응답 속도·LLM 비용 최적화는 LLM 미연동 상태라 해당되지 않습니다.

### 3.4 화면이 아닌 서버가 지키는 권한 모델

- **문제**: 프런트 라우트 가드만으로는 API 직접 호출을 막을 수 없고, 읽기 전용 데모 관리자도 필요했습니다.
- **대안과 트레이드오프**: 권한별 별도 로그인 페이지는 UX와 코드가 중복되므로 `/login` 하나로 통합하고, 서버에서 검증했습니다.
- **해결**: `ADMIN`은 `ADMIN_JWT_SECRET`, `USER`/`TEST_ADMIN`은 `USER_JWT_SECRET`으로 서명해 발급 경로를 분리했고, `/api/admin/**` 의존성에서 `TEST_ADMIN`의 GET 외 요청을 403으로 차단합니다. OAuth는 JWT state와 쿠키 nonce를 대조하며, 관리자 로그인은 5회 실패 시 15분 잠금(429)입니다. 비밀번호 비교는 `hmac.compare_digest`를 사용합니다.
- **한계**: 잠금 상태가 프로세스 메모리라 인스턴스를 늘리면 공유되지 않습니다. 일반 사용자의 이메일 로그인은 비밀번호를 검증하지 않는 프로토타입 흐름입니다.

### 3.5 동시성·성능: 현재 상태

DB 접근은 요청 단위 세션이며, 목록 조회는 필터를 파이썬에서 적용합니다. 인덱스는 `external_id`, `users.email`에 있습니다. 쿼리/API 지연 측정이나 부하 테스트는 수행하지 않았으므로 `[직접 수치 기입: 측정 시 p95 지연]` 항목으로 남깁니다.

### 3.6 실제 장애 사례

| 증상 | 원인 | 조치 |
| --- | --- | --- |
| 화면이 하얗게 비어 버림 | `useEffect` 본문이 `window.scrollTo`의 반환값을 그대로 반환 | 중괄호 본문으로 바꾸고 정리 함수 외 값은 반환하지 않는 규칙화 |
| 로그아웃 직후 관리자 화면으로 되돌아감 | 로그아웃과 라우팅 간 레이스 | 상태 정리 후 이동하도록 순서 조정 |
| Render 배포 실패 | Dockerfile/빌드 설정 불일치 | Docker 빌드를 CI 게이트에 포함해 사전 검출 |

## 4. Tech Stack & 선택 이유

| 영역 | 기술 | 선택 이유 (대안 대비) |
| --- | --- | --- |
| Frontend | React 19, Vite 8, React Router 7, Tailwind CSS v4 | 스와이프 덱처럼 상태가 많은 UI에 적합. 차트는 라이브러리 대신 SVG를 직접 구현해 번들을 가볍게 유지 |
| Backend | FastAPI, Pydantic, PyJWT | 요청 검증과 OpenAPI 문서를 자동 생성해 API 계약 우선 개발에 유리. Django 대비 가볍고 구성 자유도가 높음 |
| Data collection | httpx 기반 공식 API 어댑터 | 크롤링 대비 약관 리스크와 구조 변경 취약성이 낮음. 대신 제공 필드와 키 승인에 종속 |
| DB | SQLAlchemy 2, SQLite(로컬) / MySQL·TiDB 호환(운영) | `DATABASE_URL` 하나로 로컬·운영 전환. 마이그레이션 도구(Alembic) 없이 시작 시 `create_all`과 ALTER 보정을 사용 |
| AI | Gemini 연동 설계(미연동) | API 계약을 스텁으로 먼저 고정해 프런트·백엔드 병행 개발 |
| Infra / DevOps | Docker, GitHub Actions, Render, Netlify, GitHub Pages | Render·Netlify의 GitHub 직접 연동으로 GitHub Secrets 없이 배포. CI는 빌드·기동·헬스 체크 게이트 |

## 5. Directory Structure & API

```text
jobpick/
├─ backend/app/
│  ├─ main.py          앱 진입, CORS, /api/health
│  ├─ routers.py       auth · oauth · journey · admin 라우터
│  ├─ collectors.py    공식 API 어댑터 6종, 정규화, dedupe
│  ├─ security.py      JWT 발급·검증, 권한 게이트, 로그인 잠금
│  ├─ db.py            User/Job 모델, 세션, 스키마 보정
│  └─ data.py          합격선, 샘플 보유 역량
├─ frontend/src/
│  ├─ pages/           Home · Match · Gap · Rewrite · Rehearse · Journey · Admin · Auth
│  ├─ state.jsx        여정 상태, Pick Score
│  ├─ api.js           API 클라이언트
│  └─ data/mock.js     샘플 데이터
├─ assets/ · index.html · present.html   GitHub Pages 쇼케이스·온라인 발표
├─ docs/               요구사항, 발표 자료, 영상 제작 도구, 작업 기록
├─ rpa/                (비어 있음 — 수집 로직은 backend/app/collectors.py)
├─ Dockerfile · render.yaml · netlify.toml
└─ .github/workflows/deploy.yml
```

| Endpoint | 권한 | 역할 |
| --- | --- | --- |
| `POST /api/auth/demo` · `/login` · `/test-admin` | 공개 | 체험 / 이메일·관리자 / 읽기 전용 관리자 로그인 |
| `GET /api/auth/oauth/{provider}/login` | 공개 | Google·Naver·Kakao (설정된 경우) |
| `GET /api/jobs` | USER | 필터 + `fit`, `distance` |
| `POST /api/gap` | USER | 커버리지, 부족 역량 순위 |
| `POST /api/rewrite` · `/api/interview/score` | USER | **스텁** 응답 |
| `GET /api/admin/{stats,jobs,users}` | ADMIN · TEST_ADMIN | 조회 (통계 일부는 샘플) |
| `POST /api/admin/collect`, `POST·PUT·DELETE /api/admin/jobs`, `PATCH /api/admin/users/{email}` | ADMIN | 수집 실행, 공고 CRUD, 권한 변경 |

[Swagger UI](https://jobpick-api.onrender.com/docs) · [Health](https://jobpick-api.onrender.com/api/health) · [Live](https://jobpick.onrender.com) (무료 서버라 첫 접속에 최대 1분 소요)

## 6. Quick Start

Python 3.11, Node.js 24. `.env`는 `.env.example`을 복사해 작성하고 커밋하지 마세요. `USER_JWT_SECRET`과 `ADMIN_JWT_SECRET`은 서로 달라야 합니다.

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt     # Windows: .venv/Scripts/python
.venv/bin/python -m uvicorn backend.app.main:app --reload   # http://localhost:8000/docs

cd frontend && npm ci && npm run dev                     # http://localhost:5173
```

- `DATABASE_URL`을 비우면 로컬 SQLite(`jobpick.db`)를 사용합니다.
- 루트 `.env`의 `VITE_API_BASE_URL=http://localhost:8000`을 설정하세요. `VITE_USE_MOCK`은 앱 전체를 전환하는 스위치가 아닙니다. 체험 모드와 요청 실패 시 일부 화면이 샘플 데이터로 대체됩니다.
- 수집 확인: 관리자로 로그인 후 `POST /api/admin/collect` (소스별 API 키가 있어야 해당 소스가 동작).
- CI: 프런트 빌드, 백엔드 컴파일·Docker 빌드·기동·`/api/health` 확인. `tests/` 디렉터리가 생기면 pytest를 실행하나 **현재 자동화 테스트는 없습니다**.

## 7. 면접 예상 질문과 방어 포인트

1. **수집이 한 소스에서만 실패하면 데이터 정합성은 어떻게 되나요?** — 소스 단위 격리와 upsert 때문에 부분 성공이 허용됩니다. 다만 한 번의 수집이 단일 트랜잭션이라 중간 실패 시 롤백 범위를 설명할 수 있어야 합니다. 소스별 부분 커밋 여부를 코드로 점검해 두세요.
2. **N+1 upsert를 어떻게 개선하겠습니까?** — 키 일괄 조회 후 메모리 비교, 또는 `ON DUPLICATE KEY UPDATE` bulk upsert. TiDB에서의 배치 크기와 unique 인덱스 경합을 함께 답할 수 있어야 합니다.
3. **규칙 기반 fit 대신 임베딩/LLM을 쓴다면 무엇이 달라지나요?** — 동의어·문맥 이해는 좋아지지만 비용, 지연, 할루시네이션이 생깁니다. 근거 인용 강제(RAG), 결정적 규칙과의 하이브리드, 캐싱, 오프라인 평가셋이 핵심입니다.
4. **TEST_ADMIN 읽기 전용을 어떻게 보장했고 어떤 우회가 가능한가요?** — 서버 의존성에서 메서드로 차단합니다. GET에 부작용이 있는 엔드포인트가 생기면 깨지는 설계이므로, 엔드포인트별 정책으로 바꿀 필요가 있습니다. 로그인 잠금이 메모리 기반이라 다중 인스턴스에서 무력해지는 점도 답변 대상입니다.
5. **Pick Score 가중치 50/30/20의 근거는?** — 현재는 초기 가정값입니다. 사용자 피드백이나 실제 결과 데이터로 보정해야 하며, 점수가 합격 예측이 아니라는 점을 분명히 설명하세요.

## 8. Team

박미금(PM·DevOps) · 김모란(Backend·인증·ERD) · 홍기흥(수집·데이터·AI 설계) · 이오리(Frontend)
