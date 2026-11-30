# jobpick

**공고를 넘기고, 합격을 고르다.** 흩어진 채용 공고를 정형화하고, 지원자의 역량과 공고 사이의 거리를 Match → Gap → Rewrite → Rehearse → Journey로 보여 주는 커리어 컨설팅 프로젝트입니다.

[![CI](https://github.com/fsclass-n/jobpick/actions/workflows/deploy.yml/badge.svg)](https://github.com/fsclass-n/jobpick/actions/workflows/deploy.yml)
[![Issues](https://img.shields.io/github/issues/fsclass-n/jobpick)](https://github.com/fsclass-n/jobpick/issues)
![Repo size](https://img.shields.io/github/repo-size/fsclass-n/jobpick)
![License](https://img.shields.io/badge/license-not%20specified-lightgrey)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Tailwind](https://img.shields.io/badge/Tailwind-v4-06B6D4?logo=tailwindcss&logoColor=white)

[라이브 서비스](https://jobpick.onrender.com/) · [프로젝트 쇼케이스 / 온라인 발표](https://fsclass-n.github.io/jobpick/) · [10분 발표 영상과 3분 하이라이트 보기](https://fsclass-n.github.io/jobpick/#video)

> **구현 범위:** 공식 API 수집 어댑터와 관리자 수동 실행, 규칙 기반 매칭/갭 계산, 역할별 권한 제어가 구현되어 있습니다. Gemini 기반 자소서 생성과 면접 평가는 아직 구현되지 않았습니다. 데모 화면에는 샘플 데이터와 샘플 지표가 포함됩니다.

## 왜 만들었나

최저 공고 목록보다 중요한 질문은 **"이 공고에 지원하려면 무엇을 보완해야 하나?"**입니다. jobpick은 공고를 고르는 스와이프 덱에서 시작해 요구 역량의 차이를 보여 주고, 자소서/면접 준비 화면과 Pick Score로 이어지는 흐름을 설계했습니다. 현재 점수는 합격 확률이나 학습된 AI의 예측이 아니라 설명 가능한 규칙 기반 지표입니다.

| 단계 | 사용자 경험 | 현재 구현 |
| --- | --- | --- |
| Match | 공고 탐색·스크랩·적합도/합격 거리 확인 | 요구/보유 역량 교집합 기반 API 점수; 화면에는 샘플 레이더 값도 사용 |
| Gap | 선택한 공고의 부족 역량과 우선순위 확인 | 요구 역량 빈도, 커버리지 계산 |
| Rewrite | 자소서 문항과 누락 키워드 비교 | API는 누락 키워드만 반환; 생성형 수정 제안은 미구현 |
| Rehearse | 면접 답변 연습 | API는 길이·키워드 등에 따른 예시 점수 스텁; AI 평가는 미구현 |
| Journey | 여정의 진행 상태 확인 | 프런트 상태로 `Match × 0.5 + Coverage × 0.3 + Rehearse × 0.2` 계산 |

프런트 여정 점수는 브라우저 상태 기반이며, API `GET /api/jobs`의 `fit`(요구 역량과 서버의 기본 프로필 역량 간 교집합 비율)과 동일한 계산식이 아닙니다. **80점 합격선은 UX 기준값이지 실제 합격 예측이 아닙니다.**

## Architecture & Data Pipeline

```text
관리자 POST /api/admin/collect (수동 실행; 30분 스케줄러 없음)
    |
    v
6개 공식 API 어댑터: 사람인 / 워크넷 / HRD-Net / 나라일터 / 서울 / 경기
    |  소스별 키 확인 · HTTP 요청 · 예외 격리 · 결과 상태 보고
    v
직무 필터 / 지역·마감일 정규화 / 기술 키워드 추출
    |
    v
external_id 기준 배치 중복 제거 -> DB 기존 행 갱신 또는 신규 삽입
    |  SQLAlchemy (로컬 SQLite / DATABASE_URL로 MySQL 호환 DB)
    v
FastAPI: 공고 조회·규칙 기반 fit / 갭 분석 / 인증·관리 API
    |
    v
React SPA: 스와이프 덱 -> Match -> Gap -> Rewrite -> Rehearse -> Journey
              로그인 실패 또는 데모 체험 시 내장 샘플 공고 사용 가능
```

수집은 **관리자가 요청할 때만** 실행됩니다. API 키가 없는 소스는 건너뛰고, 소스 하나가 실패해도 다른 수집원은 계속 처리합니다. 어댑터 6종은 구현되어 있지만 키 승인·외부 API 가용성에 따라 실제 수집 결과는 달라집니다. `rpa/`는 현재 플레이스홀더이며, 수집 로직의 실제 위치는 [`backend/app/collectors.py`](backend/app/collectors.py)입니다. Playwright 기반 크롤링이나 30분 주기 동기화가 구현된 것으로 소개하지 않습니다.

## Key Technical Challenges & Solutions

| 문제 | 선택한 설계와 이유 | 현재 한계 |
| --- | --- | --- |
| 기관마다 다른 인증·JSON/XML 응답·필드 | 소스별 어댑터에서 공통 공고 스키마로 변환하고 `httpx.Client`를 공유; 예외를 소스 단위로 분리해 부분 실패 허용 | 외부 API 키/응답 변경에 의존 |
| 재수집 시 동일 공고의 중복 | 출처별 `external_id`를 부여하고 배치에서 중복 제거; DB에서는 고유 키로 조회 후 갱신 또는 추가 | 서로 다른 출처의 동일 공고를 의미적으로 병합하지는 않음 |
| "추천 이유"를 설명하기 어려움 | 요구 역량 ∩ 기본 프로필 역량 / 요구 역량 수로 `fit` 계산; 선택 공고들의 부족 역량을 빈도순으로 반환 | 서버는 고정된 기본 역량 목록을 사용; 이력서 의미 분석/합격 확률 추정은 없음 |
| 관리자 화면만 숨겨서는 권한을 보장할 수 없음 | `ADMIN` 전용 서명 키, `TEST_ADMIN` 조회 전용 게이트; 변경 요청은 서버에서 403. OAuth는 state/nonce 검증 | 관리자 로그인 실패 잠금은 프로세스 메모리 기반 |

## Auth & API Architecture

`/login` 한 곳에서 체험·이메일·설정된 OAuth 제공자(Google/Naver/Kakao)·관리자 계정으로 진입합니다. 관리자의 이메일과 비밀번호는 서버 환경 변수로만 설정합니다. `USER`는 일반 기능, `TEST_ADMIN`은 관리자 화면 조회만, `ADMIN`은 공고 CRUD·수집·회원 권한 변경이 가능합니다. 실제 변경 권한은 프런트 버튼뿐 아니라 서버의 `/api/admin/**`에서 검사합니다. **일반 사용자 이메일 로그인은 비밀번호를 검증하지 않는 프로토타입 흐름**이므로 운영용 계정 인증으로 간주해서는 안 됩니다.

| 경로 | 용도 |
| --- | --- |
| `POST /api/auth/demo`, `/api/auth/login`, `/api/auth/test-admin` | 체험·이메일·읽기 전용 관리자 로그인 |
| `GET /api/auth/oauth/providers`, `/api/auth/oauth/{provider}/login` | 설정된 소셜 로그인 제공자 확인·시작 |
| `GET /api/jobs`, `POST /api/gap` | 공고 조회/필터·규칙 기반 갭 계산 (`USER`) |
| `POST /api/rewrite`, `POST /api/interview/score` | API 계약과 스텁 응답 (`USER`, AI 생성/평가 아님) |
| `GET /api/admin/stats`, `/api/admin/jobs`, `/api/admin/users` | 관리자 조회 (`ADMIN`, `TEST_ADMIN`); 통계 일부는 샘플 |
| `POST /api/admin/collect`, `POST/PUT/DELETE /api/admin/jobs`, `PATCH /api/admin/users/{email}` | 관리자 변경 (`ADMIN`만 허용) |

OpenAPI: [Swagger UI](https://jobpick-api.onrender.com/docs) · [Health](https://jobpick-api.onrender.com/api/health)

## Tech Stack

| 영역 | 기술 / 역할 |
| --- | --- |
| Frontend | React 19, React Router 7, Vite 8, Tailwind CSS v4; SVG 차트와 반응형 카드 덱 |
| Backend | Python 3.11, FastAPI, Pydantic, PyJWT; 사용자/관리자 토큰 분리 |
| Data collection | httpx, 공식 오픈 API 6종의 소스별 수집·정형화 (수동 실행) |
| DB | SQLAlchemy 2, 로컬 SQLite, `DATABASE_URL` 기반 MySQL/TiDB 호환 연결 |
| Infra | GitHub Actions CI, Render(프런트·API), Netlify(데모 프런트), GitHub Pages(쇼케이스·발표) |

## Directory Structure

```text
frontend/src/
  pages/               Home, Match, Gap, Rewrite, Rehearse, Journey, Admin, Auth
  state.jsx             프런트 여정 상태와 Pick Score
  api.js                VITE_API_BASE_URL 기반 API 요청
  data/mock.js          샘플 공고/자소서 데이터
backend/app/
  collectors.py         공식 API 어댑터 6종과 수집 결과 정형화
  routers.py            인증, 공고, 갭, 스텁, 관리자 API
  security.py           JWT 발급/검증과 서버 권한 게이트
  db.py                 users/jobs 모델과 DB 연결
assets/video/           10분 발표·시연 영상, 3분 하이라이트
assets/slides/          PPTX에서 내보낸 16장과 발표 노트
index.html              GitHub Pages 쇼케이스
present.html            온라인 발표/발표자 보기
.github/workflows/      프런트 빌드, 백엔드 컴파일·기동/헬스 체크
```

## 로컬 실행 및 검증

Python 3.11과 Node.js 24가 필요합니다. 루트 `.env`는 [`.env.example`](.env.example)을 복사해 작성하고 **커밋하지 마세요**. 사용자/관리자 JWT 비밀키는 서로 다른 값으로 설정하며 관리자 계정·외부 API 키는 서버 환경에서만 관리합니다.

```bash
python -m venv .venv
# Windows: .venv/Scripts/python / macOS·Linux: .venv/bin/python
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn backend.app.main:app --reload
# 별도 터미널
cd frontend
npm ci
npm run dev
```

루트 `.env`의 `VITE_API_BASE_URL`은 로컬 실행 시 `http://localhost:8000`으로 설정합니다. 비워 둔다고 모든 화면이 백엔드와 분리되는 것은 아닙니다. 데모 체험/요청 실패 시 일부 화면에서 샘플 데이터를 사용하며 인증·관리 API는 별도로 요청합니다. `VITE_USE_MOCK` 배포 값은 전체 앱을 전환하는 범용 스위치가 아닙니다.

CI는 프런트 빌드, 백엔드 의존성 설치·컴파일·Docker 빌드·기동/헬스 체크를 수행합니다. 테스트 디렉터리가 있을 때만 pytest를 실행하며, 현재 자동화 테스트 수를 성과 지표로 제시하지 않습니다. 실제 사용자 데이터를 포함한 운영 관리자 화면은 데모 영상에서 노출하지 않습니다.

팀: 박미금(PM·DevOps) · 김모란(백엔드·인증·ERD) · 홍기흥(수집·데이터·AI 설계) · 이오리(프런트엔드).
