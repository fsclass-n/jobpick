# jobpick

> 공고를 고르는 서비스가 아니라, **합격까지의 거리를 줄여 주는** AI & RPA 커리어 코치

공식 오픈 API로 채용 공고를 수집·정형화하고, 하나의 **Pick 여정**으로 매칭 → 갭 분석 → 자소서 리라이팅 → 모의면접까지 이어 줍니다. 생성형 AI(Gemini) 연동을 전제로 설계했으며, 현재 AI 단계는 규칙 기반 엔진으로 동작합니다(단계별 상태는 아래 표 참고).

## Pick 여정

| 단계 | 화면 | 내용 | 상태 |
|---|---|---|---|
| 1 | **Match** `/match` | 공고별 적합도와 합격 거리, 레이더 차트, 필터·스크랩 | ✅ 규칙 기반 적합도 |
| 2 | **Gap** `/gap` | 스크랩한 공고 N개의 요구역량 집계 → 부족 역량 TOP, 주차별 보완 계획 | ✅ |
| 3 | **Rewrite** `/rewrite` | 문항별 원문 vs AI 제안 diff, 키워드 하이라이트, 수락 시 점수 변동 | 🔧 누락 키워드 분석 (Gemini 연동 예정) |
| 4 | **Rehearse** `/rehearse` | 면접관 페르소나, 압박·꼬리 질문, 답변 채점 | 🔧 규칙 기반 채점 (스텁) |
| - | **Journey** `/journey` | **Pick Score**(적합도 50 + 커버리지 30 + 면접 준비도 20)와 추이 | ✅ |

상세 요구사항: [docs/산출물/요구사항_명세서.md](docs/산출물/요구사항_명세서.md)

## 데이터 수집 (RPA)

`backend/app/collectors.py`가 공식 오픈 API에서 실제 공고를 수집해 개발·IT 직무 위주로 정형화합니다. 관리자 화면 또는 `POST /api/admin/collect`로 실행하며, 결과는 `DATABASE_URL`(기본 SQLite, 운영 TiDB)에 저장됩니다.

| 수집원 | 범위 | 환경 변수 |
|---|---|---|
| 사람인 채용공고 API | 서울·경기·인천 | `SARAMIN_ACCESS_KEY` |
| 워크넷(고용24) 채용정보 API | 전국 (XML) | `WORK24_API_KEY` |
| HRD-Net 훈련과정 API | 강의 포함 | `WORK24_API_KEY` |
| 공공데이터포털 나라일터(인사혁신처 공공취업정보) | 서울·경기·인천 | `DATA_GO_KR_API_KEY` |
| 서울 열린데이터광장 | 서울 | `SEOUL_OPEN_API_KEY` |
| 경기 잡아바 API | 경기 | `GG_DATA_API_KEY` |

키가 없는 수집원은 건너뛰고 나머지로 동작합니다.

## 팀
박미금(조장) · 이오리 · 김모란 · 홍기흥

## 링크
| 구분 | URL |
|---|---|
| GitHub | https://github.com/fsclass-n/jobpick |
| Pages | https://fsclass-n.github.io/jobpick/ |
| Demo (Netlify) | https://jobpick.netlify.app |
| Frontend (Render) | https://jobpick.onrender.com |
| API (Render) | https://jobpick-api.onrender.com |

## 기술 스택
React 19·Vite·React Router 7·Tailwind CSS v4 / FastAPI·SQLAlchemy 2·PyJWT(권한별 비밀키 분리)·httpx / TiDB(PyMySQL)·SQLite / Netlify·Render·GitHub Actions(CI)

## 권한
| 구분 | 코드 | 로그인 | 비고 |
|---|---|---|---|
| 일반 사용자 | `USER` | `/login` (샘플 데이터 체험 · 이메일 가입 · 소셜 로그인) | 체험 모드는 서버 저장 없음 |
| 테스트 관리자 | `TEST_ADMIN` | `/login` 테스트 관리자 버튼 | 관리자 화면 읽기 전용 (변경 요청 서버 403) |
| 실제 관리자 | `ADMIN` | `/login` 이메일·비밀번호 | `ADMIN_EMAIL`·`ADMIN_PASSWORD`(.env)로 진입, 전체 CRUD |

- 소셜 로그인: Google · Naver · Kakao (`{PROVIDER}_CLIENT_ID`/`{PROVIDER}_CLIENT_SECRET` 설정 시 활성화)
- 관리자 로그인은 기본 5회 실패 시 15분 잠금 (`ADMIN_LOGIN_MAX_FAILURES`·`ADMIN_LOGIN_LOCK_MINUTES`로 조정)

## API 개요
| 메서드 | 경로 | 설명 |
|---|---|---|
| GET | `/api/jobs` | 공고 목록 — 검색·지역·경력·기업규모 필터, 적합도·합격 거리 포함 |
| POST | `/api/gap` | 스크랩 공고 갭 분석 (커버리지·부족 역량) |
| POST | `/api/rewrite` | 자소서 리라이팅 (현재 스텁 — 누락 키워드 반환) |
| POST | `/api/interview/score` | 모의면접 답변 채점 (현재 스텁 — 규칙 점수) |
| POST | `/api/admin/collect` | 공고 수집 실행 (관리자) |
| GET | `/api/health` | 헬스 체크 |

전체 스펙은 서버 기동 후 `/docs`(Swagger)에서 확인할 수 있습니다.

## 환경 변수
루트 `.env` 하나로 관리하고 `.env.example`에 항목이 정리되어 있습니다.

| 구분 | 변수 |
|---|---|
| Frontend | `VITE_API_BASE_URL` (비워 두면 Mock 모드 — 샘플 데이터로 체험) |
| Backend | `APP_ENV` · `DATABASE_URL` · `CORS_ORIGINS` · `FRONTEND_URL` |
| 인증 | `USER_JWT_SECRET` · `USER_JWT_EXPIRE_MINUTES` · `ADMIN_JWT_SECRET` (서로 다른 값 필수) |
| 관리자 | `ADMIN_EMAIL` · `ADMIN_PASSWORD` · `ADMIN_LOGIN_MAX_FAILURES` · `ADMIN_LOGIN_LOCK_MINUTES` |
| OAuth | `GOOGLE/NAVER/KAKAO_CLIENT_ID` · `_CLIENT_SECRET` · `OAUTH_REDIRECT_BASE_URL` |
| 수집 | `SARAMIN_ACCESS_KEY` · `WORK24_API_KEY` · `DATA_GO_KR_API_KEY` · `SEOUL_OPEN_API_KEY` · `GG_DATA_API_KEY` · `HRD_API_URL` |

## 로컬 실행
```bash
cp .env.example .env            # DATABASE_URL 미설정 시 로컬 SQLite(jobpick.db) 자동 사용
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt     # macOS/Linux: .venv/bin/pip
.venv/Scripts/python -m uvicorn backend.app.main:app --reload             # http://localhost:8000/docs
cd frontend && npm ci && npm run dev                                      # http://localhost:5173
```

## 배포
Netlify·Render가 GitHub 연동으로 직접 빌드하며(`netlify.toml`, `render.yaml`), GitHub Actions(`.github/workflows/deploy.yml`)는 CI 게이트입니다. GitHub Secrets는 사용하지 않습니다.
- `frontend/**` 변경 → Netlify + Render 프런트 배포
- `backend/**` · `rpa/**` · `requirements.txt` · `.python-version` 변경 → Render API 배포
