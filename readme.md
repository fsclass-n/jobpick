<div align="center">

# 💼 jobpick

**공고 수집 자동화 × Pick 여정 — 합격까지의 거리를 줄여 주는 커리어 코치**

공식 오픈 API 6종에서 실제 채용 공고를 수집·정형화하고, **매칭 → 갭 분석 → 자소서 리라이팅 → 모의면접**을 하나의 여정으로 연결합니다.

[![CI](https://github.com/fsclass-n/jobpick/actions/workflows/deploy.yml/badge.svg)](https://github.com/fsclass-n/jobpick/actions/workflows/deploy.yml)
![Last Commit](https://img.shields.io/github/last-commit/fsclass-n/jobpick?color=16a34a)
![Repo Size](https://img.shields.io/github/repo-size/fsclass-n/jobpick?color=0ea5e9)
[![Issues](https://img.shields.io/github/issues/fsclass-n/jobpick?color=f97316)](https://github.com/fsclass-n/jobpick/issues)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-SQLAlchemy%202-009688?logo=fastapi&logoColor=white)
![httpx](https://img.shields.io/badge/httpx-Async%20Collectors-1ba098)
![PyJWT](https://img.shields.io/badge/PyJWT-Dual%20Secrets-000000?logo=jsonwebtokens&logoColor=white)
![TiDB](https://img.shields.io/badge/TiDB-Cloud-E30C34?logo=tidb&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-v4-06B6D4?logo=tailwindcss&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Render-2496ED?logo=docker&logoColor=white)

[**🌐 Live Demo — jobpick.onrender.com**](https://jobpick.onrender.com) · [**🎯 포트폴리오 · 온라인 발표 — fsclass-n.github.io/jobpick**](https://fsclass-n.github.io/jobpick/)

`팀 프로젝트` 박미금(조장) · 이오리 · 김모란 · 홍기흥

</div>

---

## 🎯 포트폴리오 · 온라인 발표

### **https://fsclass-n.github.io/jobpick/**

10분 발표·시연 영상과 3분 하이라이트, 핵심 기능·개발 로그를 한 페이지에서 확인할 수 있습니다. 썸네일을 누르면 그 자리에서 바로 재생됩니다.

## 📌 Overview

| 문제 | 해결 |
| :--- | :--- |
| 채용 공고가 포털·공공기관 사이트에 흩어져 있고 형식이 제각각이다 | **6종 공식 오픈 API 수집기**가 공고를 정형화해 `external_id` 기준 중복 제거·적재 |
| "이 공고에 내가 맞나"를 판단하기 어렵다 | 요구 역량 ∩ 보유 역량으로 **적합도(fit)·합격 거리**를 계산하고 레이더 차트로 시각화 |
| 부족한 역량을 어떻게 채울지 막막하다 | 스크랩한 공고의 요구 역량을 집계해 **커버리지·부족 역량 랭킹** 산출, 이후 단계로 연결 |
| 연습은 따로, 지원은 따로 — 도구가 끊긴다 | Match → Gap → Rewrite → Rehearse를 한 여정으로 묶고 **Pick Score**(50+30+20)로 통합 관리 |

> 수집은 자동화가, 판단은 데이터가 — "수집 → 정형화 → 적재 → 여정 추적"을 한 흐름으로 설계했습니다. 생성형 AI(Gemini) 연동을 전제로 설계했으며, 현재 AI 단계는 규칙 기반 엔진으로 동작합니다.

## 🏗️ Architecture & Data Pipeline

```
┌──────────────────────────────────────────────────────────────────────┐
│                        COLLECT (backend/app/collectors.py)            │
│  사람인 · 워크넷(고용24) · HRD-Net · 나라일터 · 서울열린데이터 · 경기잡아바 │
│      httpx 단일 클라이언트 · timeout 30s · 소스별 격리(한 소스 실패 시 나머지 진행) │
└──────────────────────────────┬───────────────────────────────────────┘
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│                  NORMALIZE — _is_dev · _region · _deadline · _skills  │
│  개발·IT 직무 필터 · 지역/마감일 파싱 · 요구역량 키워드 추출 · 포맷 통일    │
└──────────────────────────────┬───────────────────────────────────────┘
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│                  STORE — external_id dedupe + upsert (멱등)           │
│     SQLAlchemy · DATABASE_URL (로컬 SQLite ↔ 운영 TiDB/PyMySQL 전환)    │
│     트리거: 관리자 POST /api/admin/collect  →  added / updated / total │
└──────────────────────────────┬───────────────────────────────────────┘
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│                         SERVE — FastAPI                                │
│   GET /api/jobs(fit·distance 실시간 계산) · POST /api/gap              │
│   POST /api/rewrite · POST /api/interview/score (규칙 스텁 → Gemini 설계)│
│   인증: USER/TEST_ADMIN/ADMIN · JWT 비밀키 분리 · deps 단일 권한 게이트   │
└──────────────────────────────┬───────────────────────────────────────┘
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│          CLIENT — React 19 SPA (Vite · React Router 7 · Tailwind v4)  │
│   Match(스와이프 덱·필터) → Gap(로드맵) → Rewrite(리라이팅) → Rehearse  │
│   Journey(Pick Score 추이) · Admin(공고 CRUD·회원·수집 실행)            │
│   VITE_API_BASE_URL 비우면 서버 없이 동작하는 Mock 체험 모드              │
└──────────────────────────────────────────────────────────────────────┘
```

## 🔥 Key Technical Challenges & Solutions

**1. 소스마다 다른 인증·응답 포맷의 통합 수집**
- 문제: `serviceKey` 쿼리 인증(data.go.kr)과 헤더 키(사람인), JSON과 XML(워크넷) 혼재, `resultCode`가 소스별로 `"200"`/`"00"`으로 불일치
- 해결: 소스별 collector 함수를 `httpx.Client` 하나로 묶고, **소스 단위 예외 격리**로 한 수집원 실패가 전체 배치를 중단시키지 않게 설계. 수집 결과는 소스별 성공/실패 note와 함께 반환해 운영에서 즉시 진단 가능
- 나라일터는 개발직 비율이 낮아 지역당 2,000건(20페이지)을 넓게 스캔한 뒤 `_is_dev` 필터로 정제

**2. 재수집 시에도 깨지지 않는 적재 파이프라인 (멱등성)**
- 같은 공고가 여러 소스에서 수집되고, 재실행 시 같은 공고가 다시 들어옴
- 해결: 수집 단계에서 `external_id`로 **소스 간 dedupe**, 저장 단계에서 `external_id` 기준 **upsert**(있으면 필드 갱신, 없으면 삽입) — 몇 번을 실행해도 결과가 수렴

**3. 화면이 아니라 서버가 지키는 3단 권한 모델**
- `USER` / `TEST_ADMIN`(공개 체험 계정, 읽기 전용) / `ADMIN`(전체 CRUD)의 경계를 프런트 라우트 가드가 아닌 `deps.require_admin_view` 단일 진입점에서 강제
- `USER_JWT_SECRET`과 `ADMIN_JWT_SECRET`을 분리해 토큰 발급 경로 자체를 격리, 관리자 로그인 5회 실패 → 15분 잠금(429)
- 별도 관리자 페이지 없이 `/login` 하나로 통합 — `ADMIN_EMAIL`/`ADMIN_PASSWORD` 판별 + 회원 관리에서 ADMIN으로 지정된 계정도 같은 비밀번호로 진입

**4. 로컬과 운영을 같은 코드로 — Mock 모드와 DB 전환**
- `DATABASE_URL` 하나로 SQLite(로컬, 설정 불필요) ↔ TiDB/PyMySQL(운영) 전환, 기동 시 시드 없이 실제 수집 데이터로 시작
- 프런트는 `VITE_API_BASE_URL`이 비어 있으면 `src/data/mock.js` 체험 모드로 자동 전환 → 백엔드 없이도 UI 전체 시연 가능

**5. 추천 로직 — "합격 거리"의 산출**
- `fit = 요구역량 ∩ 보유역량 / 요구역량 수` → 적합도(0–100), `distance = CUTOFF(80) − fit` → 합격까지 남은 거리. 쿼리 시점에 계산해 공고 갱신·프로필 변경에 즉시 반영
- 갭 분석은 스크랩 공고들의 요구 역량을 `Counter`로 빈도 집계 → 커버리지 %·부족 역량 랭킹. 단계별 결과는 **Pick Score**(적합도 50 + 커버리지 30 + 면접 준비도 20)로 통합

## ✨ Pick 여정

| 단계 | 화면 | 내용 | 상태 |
| :--- | :--- | :--- | :--- |
| 1 | **Match** `/match` | 공고별 적합도·합격 거리, 레이더 차트, 검색·지역·경력·규모 필터, 스크랩 | ✅ |
| 2 | **Gap** `/gap` | 스크랩 공고 요구역량 집계 → 부족 역량 TOP, 주차별 보완 계획 | ✅ |
| 3 | **Rewrite** `/rewrite` | 문항별 원문 vs 제안 diff, 키워드 하이라이트 | 🔧 누락 키워드 분석 (Gemini 연동 예정) |
| 4 | **Rehearse** `/rehearse` | 면접관 페르소나, 압박·꼬리 질문, 답변 채점 | 🔧 규칙 기반 채점 (스텁) |
| - | **Journey** `/journey` | Pick Score와 추이, 여정 진행률 | ✅ |
| - | **Admin** `/admin` | 통계, 공고 CRUD, 수집 실행, 회원·권한 관리 | ✅ |

## 🧰 Tech Stack

| 구분 | 스택 |
| :--- | :--- |
| **Frontend** | React 19 · Vite 8 · React Router 7 · Tailwind CSS v4 · 스와이프 덱 + 벤토 그리드 UI |
| **Backend** | FastAPI · SQLAlchemy 2 · PyJWT (권한별 비밀키 분리) · Pydantic |
| **RPA / Data** | httpx 수집기 6종 (공식 오픈 API) · 정형화 파이프라인 (필터·파싱·dedupe·upsert) |
| **DB** | TiDB Cloud (PyMySQL, 운영) · SQLite (로컬 기본값) — `DATABASE_URL` 전환 |
| **Infra** | Docker (Render Web Service) · Render Static Site · Netlify (미러) · GitHub Actions CI |

## 📂 Directory Structure

```
jobpick/
├── frontend/
│   └── src/
│       ├── pages/            # Home · Match · Gap · Rewrite · Rehearse · Journey · Admin · Auth
│       ├── components/       # Layout · JourneyBar · ui
│       ├── state.jsx         # 인증·스크랩·여정 전역 상태
│       ├── api.js            # VITE_API_BASE_URL 기반 API 클라이언트
│       └── data/mock.js      # 서버 없이 체험하는 Mock 데이터
├── backend/app/
│   ├── main.py               # 앱 진입 · /api/health
│   ├── routers.py            # auth · oauth · journey API · admin API
│   ├── collectors.py         # 6종 오픈 API 수집기 (격리·정형화·dedupe)
│   ├── db.py                 # SQLAlchemy 세션 · 모델 · external_id upsert
│   ├── security.py           # JWT 발급·검증 · require_user/require_admin_view
│   └── data.py               # CUTOFF · 프로필 역량 상수
├── rpa/                      # (수집 로직은 backend/app/collectors.py에 통합)
├── docs/                     # 요구사항 명세서 · 산출물 · 진행일지 · 작업 기록(md/)
├── netlify.toml · render.yaml · docker-compose.yml · Dockerfile
└── .github/workflows/deploy.yml   # CI 게이트 (프런트 빌드 + 백엔드 기동·헬스 체크)
```

## 🔐 권한 모델

| 구분 | 코드 | 로그인 | 비고 |
| :--- | :--- | :--- | :--- |
| 일반 사용자 | `USER` | `/login` (체험 · 이메일 가입 · 소셜) | 체험 모드는 서버 저장 없음 |
| 테스트 관리자 | `TEST_ADMIN` | `/login` 테스트 관리자 버튼 | 관리자 화면 읽기 전용 — 변경 요청 서버 403 |
| 실제 관리자 | `ADMIN` | `/login` 이메일·비밀번호 | `ADMIN_EMAIL`·`ADMIN_PASSWORD`로 진입, 전체 CRUD |

- 소셜 로그인: Google · Naver · Kakao (`{PROVIDER}_CLIENT_ID`/`_CLIENT_SECRET` 설정 시 활성화)
- 관리자 로그인은 기본 5회 실패 시 15분 잠금 (`ADMIN_LOGIN_MAX_FAILURES`·`ADMIN_LOGIN_LOCK_MINUTES`)

## ⚙️ 환경 변수

루트 `.env` 하나로 관리 — 항목은 [`.env.example`](.env.example)에 그룹별로 정리되어 있습니다.

| 구분 | 변수 |
| :--- | :--- |
| Frontend | `VITE_API_BASE_URL` (비우면 Mock 모드) |
| Backend | `APP_ENV` · `DATABASE_URL` · `CORS_ORIGINS` · `FRONTEND_URL` |
| 인증 | `USER_JWT_SECRET` · `USER_JWT_EXPIRE_MINUTES` · `ADMIN_JWT_SECRET` (서로 다른 값 필수) |
| 관리자 | `ADMIN_EMAIL` · `ADMIN_PASSWORD` · `ADMIN_LOGIN_MAX_FAILURES` · `ADMIN_LOGIN_LOCK_MINUTES` |
| OAuth | `GOOGLE/NAVER/KAKAO_CLIENT_ID` · `_CLIENT_SECRET` · `OAUTH_REDIRECT_BASE_URL` |
| 수집 | `SARAMIN_ACCESS_KEY` · `WORK24_API_KEY` · `DATA_GO_KR_API_KEY` · `SEOUL_OPEN_API_KEY` · `GG_DATA_API_KEY` · `HRD_API_URL` |

## 🚀 로컬 실행

```bash
cp .env.example .env            # DATABASE_URL 미설정 시 로컬 SQLite(jobpick.db) 자동 사용
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt     # macOS/Linux: .venv/bin/pip
.venv/Scripts/python -m uvicorn backend.app.main:app --reload             # http://localhost:8000/docs
cd frontend && npm ci && npm run dev                                      # http://localhost:5173
```

## 📦 배포

Netlify·Render가 GitHub 연동으로 직접 빌드하며(`netlify.toml`, `render.yaml`), GitHub Actions는 CI 게이트입니다. GitHub Secrets는 사용하지 않습니다.

- `frontend/**` 변경 → Netlify + Render 프런트 배포
- `backend/**` · `requirements.txt` · `.python-version` 변경 → Render API 배포

## 🔗 링크

| 구분 | URL |
| :--- | :--- |
| 포트폴리오 · 온라인 발표 (GitHub Pages) | https://fsclass-n.github.io/jobpick/ |
| Demo (Netlify) | https://jobpick.netlify.app |
| Frontend (Render) | https://jobpick.onrender.com |
| API (Render · Swagger) | https://jobpick-api.onrender.com/docs |
