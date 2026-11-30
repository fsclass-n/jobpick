"""jobpick 진행일지 · 산출물 문서 생성 — datapick 파이프라인 이식.

- 진행일지: templates/ 의 원본 빈 양식에서 빈 칸만 채움 (표 틀 · 기간 · 조 · 보고자 유지,
  보고자는 발표자 이오리 로 교체, 셀 여백 표준 스타일 적용)
- 산출물: hwpx_writer.Document 로 표준 보고서 디자인 직접 생성
- 실행: pywin32 · PyMuPDF 가 설치된 Python (한글 2020 이상 필요)
  예) /d/git/202605/recipepick/.venv/Scripts/python docs/tools/build_docs.py
- PDF: docs/pdf/ 에 원본과 같은 파일 이름으로 저장
"""

from __future__ import annotations

import html
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from hwpx_writer import Document

DOCS = Path(__file__).resolve().parent.parent
OUT_DIR = DOCS / "산출물"
PDF_DIR = DOCS / "pdf"
TEMPLATES = DOCS / "tools" / "templates"

TEAM = "박미금(조장·PM/DevOps) · 김모란(백엔드·인증·ERD) · 홍기흥(RPA·데이터·AI) · 이오리(프런트엔드)"
TOPIC = "jobpick — 생성형 AI × RPA 기반 맞춤형 커리어 컨설팅 플랫폼"
COURSE = "[K-Digital] 심화_생성형 AI와 AWS 클라우드를 활용한 풀스택 & 자동화 실무 개발 Final-Project"
REPO = "https://github.com/fsclass-n/jobpick"
SERVICE = "https://jobpick.onrender.com (API 문서: https://jobpick-api.onrender.com/docs)"
PORTFOLIO = "https://fsclass-n.github.io/jobpick/"

# ============================================================================ 1. 진행일지 (행 번호 → 줄 목록)
# 행: 1 주제 · 2 팀원 · 3 수행과제 · 4 도달목표 · 5 지시사항 · 6 수행사항 · 7 미수행사항 · 8 수행결과
#     9 마감회의 · 10 문제점 · 11 미해결 사항 및 과제 · 12 차기 주제   (0 기간 · 13 보고자 는 원본 유지)
COMMON = {1: [TOPIC], 2: [TEAM]}
JOURNAL = {
    "프로젝트_진행일지_1단계_기획분석.hwpx": {
        3: ["주제 선정, 요구사항 분석, 수집 가능 채용 데이터 소스 조사, 팀 역할 분담"],
        4: ["요구사항 명세서 작성, 수집원 목록 확정, 개발 환경 구성 완료"],
        5: ["공식 오픈 API 우선 사용. 크롤링은 약관·robots.txt 확인 후 최소화. 역할에 맞는 업무 분배"],
        6: ["[완료] 채용 플랫폼 서비스 분석 및 차별점 도출 — '점수만 알려주는' 매칭이 아니라 행동으로 이어지는 여정",
            "[완료] 공식 오픈 API 6종 조사: 사람인·워크넷·HRD-Net·나라일터·서울 열린데이터·경기 잡아바",
            "[완료] 고용24 채용정보 목록 API 개인 신청 불가 확인 → 공공데이터포털·서울 열린데이터를 주 수집원으로 선정",
            "[완료] 잡코리아는 공식 API 부재와 약관상 크롤링 제한으로 대상 제외",
            "[완료] 요구사항 명세서 작성(docs/산출물/요구사항_명세서.md)",
            "[완료] GitHub 저장소 생성, Python venv·기본 디렉터리 구조(frontend·backend·rpa·docs) 확정"],
        7: ["없음(사람인 API 접근키 승인 대기 중)"],
        8: ["[완료] 요구사항 명세서 작성 완료, 수집원 6종 선정, 저장소·개발 환경 확정"],
        9: ["수집원 확정안 승인. 2단계 설계 범위(아키텍처·ERD·API 명세) 합의"],
        10: ["고용24 채용정보 목록·상세 API가 개인 신청 불가 → 대체 수집원 조합 필요"],
        11: ["[미해결] 사람인 API 접근키 승인 여부, Pick Score 가중치 산정 근거"],
        12: ["시스템 아키텍처·ERD·API 명세 설계"],
    },
    "프로젝트_진행일지_2단계_설계.hwpx": {
        3: ["시스템 아키텍처 설계, DB 스키마(ERD), API 명세, 인증·권한 설계, 화면 흐름 설계"],
        4: ["구현 가능한 수준의 설계 산출물: 아키텍처·ERD·API 목록·권한 정책·디자인 방향"],
        5: ["SQLite↔MySQL 전환 가능한 DB 추상화. 별도 관리자 로그인 페이지 없이 단일 로그인 설계"],
        6: ["[완료] users·jobs 2개 테이블 ERD 설계 및 컬럼 정의(external_id·radar·skills 등)",
            "[완료] 기술 스택 선정: FastAPI·SQLAlchemy 2·PyJWT / React 19·Vite·Tailwind v4",
            "[완료] 수집 파이프라인 설계: 소스별 어댑터 → 정규화 → external_id dedupe → upsert",
            "[완료] 인증 설계: USER/ADMIN JWT 시크릿 분리, OAuth state·nonce 검증, 관리자 로그인 잠금",
            "[완료] 권한 모델 설계: USER / TEST_ADMIN(읽기 전용) / ADMIN(전체 CRUD)"],
        7: ["자동 수집 스케줄러 설계(수동 실행 방식으로 축소 결정)"],
        8: ["[완료] ERD·API 명세 확정, 권한 정책 문서화, 디자인 시스템 방향(네이비·코랄·민트) 확정"],
        9: ["관리자 로그인 통합 방식과 TEST_ADMIN 읽기 전용 정책 승인"],
        10: ["관리자 로그인 페이지 분리 시 인증 흐름·코드 중복 → 단일 /login 통합으로 결정"],
        11: ["[미해결] Gemini 연동 범위(리라이팅·면접 평가) — API 계약 스텁 우선으로 결정"],
        12: ["프런트엔드·백엔드·수집기 구현"],
    },
    "프로젝트_진행일지_3단계_구현.hwpx": {
        3: ["React SPA 화면 구현, FastAPI 백엔드·인증 구현, 수집기 6종 구현, 관리자 콘솔 구현"],
        4: ["로컬 환경에서 전체 여정(Match→Gap→Rewrite→Rehearse→Journey) 동작 완료"],
        5: ["기능 구현 우선, 미연동 AI 기능은 API 계약 스텁으로 명시. 화면·서버 양쪽 권한 검사"],
        6: ["[완료] Match: 공고 카드·필터(서울·경기·인천 + AI·개발·데이터), 적합도·합격 거리, 레이더 차트",
            "[완료] Gap: 요구 역량 빈도 집계, 커버리지·부족 역량 랭킹·주차별 플랜 구현",
            "[완료] Rewrite·Rehearse: 스텁 응답을 표기한 UI 구현(Gemini 연동 계약 확정)",
            "[완료] Journey: Pick Score(50/30/20)와 여정 진행 화면 구현",
            "[완료] Admin: 통계, 공고 CRUD, 회원·권한 관리, 수집 실행 버튼 구현",
            "[완료] 인증: 단일 /login 통합, 체험·이메일·OAuth·관리자 진입, 5회 실패 15분 잠금",
            "[완료] 수집기: 실제 API 응답 프로브로 서비스명·필드 재매핑(recMntList·GGJOBABARECRUSTM), 오탐 필터(복합 패턴+비IT 차단) 적용"],
        7: ["Gemini 실제 연동(스텁 유지), 자동화 테스트 코드 작성"],
        8: ["[완료] 전 화면·주요 API 동작 확인, 샘플 체험 모드, 권한 3종 흐름 검증 완료",
            "[완료] 실제 키로 3개 소스 수집 검증 — 나라일터 3 · 서울 27 · 경기 63 = 93건 적재"],
        9: ["배포 대상(Render·Netlify·GitHub Pages) 확정, 발표 자료 제작 착수 합의"],
        10: ["useEffect에서 window.scrollTo 반환값 반환으로 화면 백화 → 중괄호 본문 규칙으로 수정 / 로그아웃 직후 관리자 화면 복귀 레이스 → 상태 정리 순서 조정"],
        11: ["[미해결] 관리자 모니터링 지표는 샘플 데이터, 자동화 테스트 부재"],
        12: ["운영 배포·CI 구성·발표 자료 제작"],
    },
    "프로젝트_진행일지_4단계_배포.hwpx": {
        3: ["Render·Netlify 배포, CI 파이프라인 구성, GitHub Pages 쇼케이스, 발표 산출물 제작"],
        4: ["jobpick.onrender.com·jobpick.netlify.app·GitHub Pages 라이브 공개"],
        5: ["GitHub Secrets 없이 Netlify·Render GitHub 직접 연동 배포. CI 통과 커밋만 배포"],
        6: ["[완료] render.yaml(API Web Service·정적 사이트)·netlify.toml 작성 및 환경 변수 분리",
            "[완료] Docker 기반 API 배포, /api/health·/health·/healthz 헬스 체크 추가",
            "[완료] GitHub Actions CI: 경로 필터, 프런트 빌드, 백엔드 컴파일·Docker 빌드·기동·헬스 체크",
            "[완료] GitHub Pages 쇼케이스 제작(커리어 콘솔 레이아웃, 챕터 영상)",
            "[완료] 온라인 발표 present.html 제작"],
        7: ["운영 DB 추가 수집 스케줄링(수동 실행 유지)"],
        8: ["[완료] 3개 배포 URL 라이브, 온라인 발표·영상·문서 패키지 동작 확인",
            "[완료] 운영 TiDB에 실데이터 적재 — 수집 공고 93건(나라일터·서울·경기)"],
        9: ["발표 리허설 일정 확정, 피드백 수집 항목 합의"],
        10: ["Render Docker 빌드 설정 불일치 → CI에 Docker 빌드 포함해 사전 검출 / Pages 영상 종료 후 버튼 미동작·모바일 가로 오버플로 → CSS·상태 수정 / 환경 변수 저장 후 컨테이너 미재시작으로 미적용 → 재배포 절차 문서화"],
        11: ["[미해결] 무료 플랜 콜드 스타트로 첫 접속 최대 1분 지연"],
        12: ["발표 리허설·회고·문서 보완"],
    },
    "프로젝트_진행일지_5단계_피드백.hwpx": {
        3: ["발표 리허설, 프로젝트 회고, README·문서 최종 정리, 개선 로드맵 작성"],
        4: ["발표 완료, 회고와 한계·개선 과제 문서화, 문서 패키지 완성"],
        5: ["구현·스텁·샘플 구분을 문서에 명시. 실측 없는 지표 작성 금지"],
        6: ["[완료] 10분 발표 리허설 및 예상 질문 준비",
            "[완료] 구현 범위 재점검: 구현(수집·매칭·권한) vs 스텁(Gemini 리라이팅·면접 평가) 구분 명시",
            "[완료] README를 면접 대비 버전으로 재작성(파이프라인·트레이드오프·예상 질문)",
            "[완료] 진행일지·산출물 문서 완성 및 PDF 변환",
            "[완료] 회고 작성: 성과, 한계, 2차 이터레이션 과제 정리"],
        7: ["실사용자 피드백 수집·반영(추후 과제)"],
        8: ["[완료] 발표 완료. 문서 패키지(진행일지·산출물·README·PPTX·영상) 완성"],
        9: ["2차 이터레이션 과제 합의: 수집 스케줄러·Gemini 연동·자동화 테스트·bulk upsert"],
        10: ["시연 시 무료 서버 콜드 스타트로 첫 로딩 지연 → 시연 전 warm-up으로 대응"],
        11: ["[미해결] AI 실연동, 수집 스케줄러, 자동화 테스트, 이메일 로그인 비밀번호 검증 부재"],
        12: ["2차 이터레이션: 스케줄러·AI 연동·테스트 강화·성능 개선"],
    },
}

JOURNAL_CONTENT_PARA = "2"   # 원본 양식에서 내용 셀(왼쪽 정렬)이 쓰는 문단 모양


def _para_xml(text: str, para_pr: str, char_pr: str) -> str:
    return (f'<hp:p id="0" paraPrIDRef="{para_pr}" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0">'
            f'<hp:run charPrIDRef="{char_pr}"><hp:t>{html.escape(text, quote=False)}</hp:t></hp:run></hp:p>')


def fill_journal(template: Path, out: Path, rows: dict) -> None:
    """원본 빈 양식의 빈 셀에만, 그 셀의 문단 · 글자 모양 그대로 내용을 넣는다."""
    rows = {**COMMON, **rows}
    with zipfile.ZipFile(template) as z:
        items = {n: z.read(n) for n in z.namelist()}
        infos = {i.filename: i for i in z.infolist()}
    xml = items["Contents/section0.xml"].decode("utf-8")

    def repl(m):
        tc = m.group(0)
        col, row = map(int, re.search(r'<hp:cellAddr colAddr="(\d+)" rowAddr="(\d+)"', tc).groups())
        target = (row in (1, 2) and col == 2) or (3 <= row <= 12 and col == 1)
        if not target or row not in rows or re.search(r"<hp:t>[^<]+</hp:t>", tc):
            return tc
        p = re.search(r'<hp:p id="0" paraPrIDRef="(\d+)"[^>]*><hp:run charPrIDRef="(\d+)"', tc)
        body = "".join(_para_xml(t, p.group(1), p.group(2)) for t in rows[row])
        return re.sub(r"(<hp:subList[^>]*>).*?(</hp:subList>)", lambda s: s.group(1) + body + s.group(2), tc, count=1, flags=re.S)

    xml = re.sub(r"<hp:tc .*?</hp:tc>", repl, xml, flags=re.S)
    xml = xml.replace("조휘일", "이오리")
    # 표준 스타일: 셀 내부 여백 상하 2mm · 좌우 2.5mm (표 틀 · 행 · 열은 그대로)
    xml = re.sub(r'<hp:(cellMargin|inMargin) left="\d+" right="\d+" top="\d+" bottom="\d+"/>',
                 lambda m: f'<hp:{m.group(1)} left="709" right="709" top="567" bottom="567"/>', xml)
    xml = xml.replace('hasMargin="0"', 'hasMargin="1"')
    items["Contents/section0.xml"] = xml.encode("utf-8")
    # 표준 스타일: 셀 본문 문단(왼쪽 정렬) 줄 간격 130% · 항목 아래 1pt → 1쪽 양식 유지
    header = items["Contents/header.xml"].decode("utf-8")
    content_pp = re.search(r'<hp:cellAddr colAddr="1" rowAddr="6"', xml) and JOURNAL_CONTENT_PARA

    def tune(m):
        pp = m.group(0)
        if f'id="{content_pp}"' not in pp:
            return pp
        pp = re.sub(r'<hh:lineSpacing type="PERCENT" value="\d+"', '<hh:lineSpacing type="PERCENT" value="130"', pp)
        return re.sub(r'<hc:next value="\d+"', '<hc:next value="100"', pp)

    items["Contents/header.xml"] = re.sub(r"<hh:paraPr id=.*?</hh:paraPr>", tune, header, flags=re.S).encode("utf-8")
    with zipfile.ZipFile(out, "w") as z:
        for name, data in items.items():
            z.writestr(infos[name], data, compress_type=zipfile.ZIP_STORED if name == "mimetype" else zipfile.ZIP_DEFLATED)


# ============================================================================ 2. 산출물
BREAKS: dict[str, set] = {}   # 산출물별로 쪽 나눔이 필요한 제목 (2차 배치 검사 결과)


def new_doc(no: str, title: str, stage: str, period: str) -> Document:
    d = Document(f"jobpick  ·  {no}. {title}", frozenset(BREAKS.get(no, ())))
    d.title(f"{no}. {title}", TOPIC)
    d.meta([["프로젝트", TOPIC], ["과정", COURSE], ["단계", stage], ["기간", period],
            ["작성", f"3조 · {TEAM}"], ["서비스", SERVICE], ["저장소", REPO]])
    return d


def output_01() -> Document:
    d = new_doc("01", "기획·분석 산출물", "1단계 기획·분석", "2026.11.23 ~ 11.24")

    d.h1("1. 프로젝트 개요")
    d.p("jobpick은 흩어진 채용 공고를 **공식 오픈 API**로 수집·정규화하고, 지원자의 보유 역량과 공고 요구 역량의 차이를 분석해 \"이 공고에 지원하려면 무엇을 보완해야 하는가\"를 보여 주는 커리어 컨설팅 플랫폼이다. 공고 탐색부터 자소서·면접 준비까지 Match → Gap → Rewrite → Rehearse → Journey의 하나의 여정으로 설계한다.")
    d.p("핵심 지표는 **Pick Score**(서류 적합도 50% + 역량 커버리지 30% + 면접 준비도 20%, 합격선 80점)이며, 신규 사용자는 문서·스크랩·보유 역량이 없으므로 0점에서 시작한다.")

    d.h1("2. 문제 정의")
    d.table(["기존 구직 서비스의 한계", "jobpick의 접근"],
        [["공고가 포털·공공기관에 분산되고 형식이 제각각", "공식 오픈 API 6종을 공통 스키마로 정규화, external_id로 식별"],
         ["공고와 내 역량의 적합 여부를 직관으로 판단", "요구 역량 ∩ 보유 역량으로 적합도(fit)와 합격선(80)까지의 거리를 계산"],
         ["부족 역량을 알아도 다음 행동으로 이어지지 않음", "선택 공고의 요구 역량을 집계해 부족 역량 우선순위와 주차별 플랜 제시"],
         ["공고 탐색·자소서·면접 도구가 분리", "Pick Score(50/30/20)로 단계 진행을 통합 관리"]],
        widths=[46, 54])

    d.h1("3. 요구사항 분석")
    d.h2("3.1 기능 요구사항")
    d.table(["ID", "요구사항", "우선순위"],
        [["FR-01", "공고 수집: 공식 오픈 API에서 서울·경기·인천 개발·IT직 공고 수집(강의 포함)", "상"],
         ["FR-02", "공고 매칭: 카드 목록·검색·필터·정렬, 적합도·레이더 차트, 스크랩·목표 공고", "상"],
         ["FR-03", "갭 분석: 스크랩 공고의 요구 역량 집계 → 커버리지·부족 역량 랭킹·보완 플랜", "상"],
         ["FR-04", "자소서 리라이팅: 문항별 원문 vs 제안 diff, 키워드 반영률, 수락 시 점수 반영", "중"],
         ["FR-05", "모의면접: 면접관 페르소나·꼬리 질문·답변 채점", "중"],
         ["FR-06", "Pick 여정: Pick Score 산출·추이·다음 행동 추천", "상"],
         ["FR-07", "인증: 이메일 가입·로그인, Google·Naver·Kakao 소셜 로그인, 샘플 체험", "상"],
         ["FR-08", "권한: USER / TEST_ADMIN(읽기 전용) / ADMIN(전체 CRUD)", "상"],
         ["FR-09", "관리자: 통계·공고 CRUD·회원 권한 관리·수집 실행", "상"]],
        widths=[12, 74, 14], align=["C", "L", "C"])
    d.h2("3.2 비기능 요구사항")
    d.table(["ID", "요구사항", "기준"],
        [["NFR-01", "수집 정합성", "약관·robots.txt 위반 수집 금지 — 공식 API만 사용, 출처 배지 표기"],
         ["NFR-02", "수집 복원력", "한 소스 실패·키 미설정이어도 나머지 소스 수집 진행, 소스별 결과 보고"],
         ["NFR-03", "데이터 멱등성", "재수집·중복 소스 공고도 external_id 기준 1건으로 수렴"],
         ["NFR-04", "권한 강제", "화면 가드가 아닌 서버 엔드포인트에서 권한 검사(TEST_ADMIN 쓰기 403)"],
         ["NFR-05", "배포 자동화", "GitHub 연동 빌드, GitHub Secrets 0개, CI 통과 커밋만 배포"],
         ["NFR-06", "체험성", "가입 없이 샘플 데이터로 전체 여정 체험(Mock 모드)"]],
        widths=[12, 24, 64], align=["C", "C", "L"])

    d.h1("4. 수집원 선정")
    d.p("민간 포털 직접 크롤링은 약관 위반 소지가 있어 **공식 API·공공데이터만** 사용한다. 개인 즉시 발급 채널을 주 수집원으로 하고, 승인제 키는 발급 후 자동 활성화되도록 둔다.")
    d.table(["수집원", "엔드포인트", "인증 키", "데이터"],
        [["나라일터(인사혁신처)", "apis.data.go.kr/1051000/recruitment/list", "DATA_GO_KR_API_KEY", "공공·민간 채용, 수도권 지역 필터"],
         ["서울 일자리플러스센터", "openapi.seoul.go.kr:8088 …/recMntList/", "SEOUL_OPEN_API_KEY", "서울 민간기업 공고 39,000+"],
         ["경기 잡아바(경기데이터드림)", "openapi.gg.go.kr/GGJOBABARECRUSTM", "GG_DATA_API_KEY", "경기 채용 460,000+ 레코드"],
         ["사람인(승인 대기)", "oapi.saramin.co.kr/job-search", "SARAMIN_ACCESS_KEY", "IT·인터넷 직종, 수도권"],
         ["워크넷(고용24)", "openapi.work.go.kr", "WORK24_API_KEY", "지역별 채용, 기관 신청 필요"],
         ["HRD-Net 훈련과정", "hrd.go.kr 오픈 API", "WORK24_API_KEY", "NCS 정보통신 훈련·강의"]],
        widths=[24, 34, 22, 20], align=["L", "L", "C", "L"])
    d.caption("잡코리아는 공식 API 부재·약관상 크롤링 제한으로 대상에서 제외했다.")

    d.h1("5. 범위 · 역할 · 일정")
    d.table(["역할", "담당", "범위"],
        [["조장 · PM/DevOps", "박미금", "일정·배포 파이프라인·환경 변수·CI 관리"],
         ["백엔드 · 인증 · ERD", "김모란", "FastAPI, DB 스키마·마이그레이션, JWT·권한·OAuth"],
         ["RPA · 데이터 · AI", "홍기흥", "수집기·정규화·스킬 추출, 분석 엔진 계약, 영상 자산"],
         ["프런트엔드", "이오리", "React SPA 전 화면, 여정 상태, 쇼케이스·발표"]],
        widths=[26, 12, 62], align=["L", "C", "L"])
    d.table(["단계", "기간", "산출물"],
        [["1 기획·분석", "11.23~11.24", "요구사항 명세서 · 수집원 선정"],
         ["2 설계", "11.25~11.27", "아키텍처 · ERD · API 명세 · 권한 정책"],
         ["3 구현", "11.30~12.09", "전 화면 · API · 수집기 · 관리자 콘솔"],
         ["4 배포", "12.10~12.17", "운영 배포 · CI · GitHub Pages · 발표 자산"],
         ["5 피드백", "12.18~12.21", "발표 · 회고 · 문서 패키지"]],
        widths=[20, 22, 58], align=["C", "C", "L"])
    return d


def output_02() -> Document:
    d = new_doc("02", "설계 산출물", "2단계 설계", "2026.11.25 ~ 11.27")

    d.h1("1. 시스템 아키텍처")
    d.p("수집(공식 API 어댑터) → 정규화(직무 필터·지역·마감일·기술 키워드) → 적재(external_id dedupe + upsert) → 서빙(FastAPI) → 표현(React SPA)의 단방향 파이프라인으로 설계했다. 수집은 관리자가 `POST /api/admin/collect`로 수동 실행하며, API 키가 없는 소스는 자동으로 건너뛴다.")
    d.table(["계층", "구성", "설계 근거"],
        [["수집", "backend/app/collectors.py — 소스별 어댑터 6종, httpx 동기 클라이언트", "소스마다 인증·응답(JSON/XML)·필드명이 달라 어댑터로 격리"],
         ["정규화", "_is_dev(복합 패턴+비IT 차단) · _region · _deadline · _skills(TECH_TERMS+한글 별칭)", "'홀서버'·'금형개발' 같은 오탐과 'C' 부분 일치를 단어 경계로 차단"],
         ["적재", "external_id(소스 접두사) dedupe → DB 조회 후 update/insert", "같은 공고가 여러 소스·재수집으로 들어와도 1건 수렴"],
         ["서빙", "FastAPI + SQLAlchemy 2 — /api/jobs(fit·distance 실시간 계산)", "공고 갱신·프로필 변경에 즉시 반영하려면 저장값이 아닌 계산"],
         ["표현", "React 19 SPA — 여정 상태는 프런트 컨텍스트, Mock 폴백 분리", "VITE_API_BASE_URL이 비면 서버 없이 체험(Mock)"]],
        widths=[12, 46, 42], align=["C", "L", "L"])

    d.h1("2. 데이터베이스 설계(ERD)")
    d.h2("2.1 users")
    d.table(["컬럼", "타입", "제약", "설명"],
        [["id", "INT", "PK, auto", "기본키"],
         ["email", "VARCHAR(255)", "UNIQUE, INDEX", "로그인 식별자(.test/.local 테스트 도메인 허용)"],
         ["name", "VARCHAR(80)", "", "표시 이름 — 소셜 로그인은 제공자 프로필 이름"],
         ["role", "VARCHAR(20)", "기본 USER", "USER / TEST_ADMIN / ADMIN"],
         ["provider · provider_id", "VARCHAR", "nullable", "소셜 로그인 제공자·ID"],
         ["pw_hash", "VARCHAR", "nullable", "이메일 가입 비밀번호 해시(PBKDF2)"]],
        widths=[26, 18, 20, 36], align=["L", "C", "L", "L"])
    d.h2("2.2 jobs")
    d.table(["컬럼", "타입", "제약", "설명"],
        [["id", "INT", "PK, auto", "기본키"],
         ["external_id", "VARCHAR(120)", "UNIQUE, INDEX", "소스 접두사+원본 ID(narajater:·seoul:·gg:)"],
         ["company · title", "VARCHAR", "", "회사명 · 공고 제목"],
         ["region · career · size", "VARCHAR", "", "지역 · 경력 · 기업 규모"],
         ["source", "VARCHAR(40)", "", "수집원 라벨 — 카드 소스 배지로 표시"],
         ["deadline", "VARCHAR(10)", "", "마감일(YYYY-MM-DD 정규화)"],
         ["skills · values", "TEXT(JSON)", "", "요구 역량 · 인재상 배열"],
         ["radar", "TEXT(JSON)", "", "레이더 차트 5축(자격·우대·인재상·경력·키워드)"],
         ["url", "VARCHAR", "", "원본 공고 링크"]],
        widths=[26, 18, 20, 36], align=["L", "C", "L", "L"])
    d.p("기동 시 `ALTER TABLE` 마이그레이션으로 신규 컬럼(deadline·radar·external_id·url)을 자동 추가하고, external_id가 없는 레거시 시드 행은 정리한다. `DATABASE_URL` 하나로 로컬 SQLite ↔ 운영 TiDB(PyMySQL, SSL)를 전환한다.")

    d.h1("3. API 설계")
    d.table(["분류", "메서드 · 경로", "설명"],
        [["인증", "POST /api/auth/signup · /login", "이메일 가입·로그인 — USER JWT"],
         ["인증", "POST /api/auth/demo", "샘플 데이터 즉시 체험(서버 저장 없음)"],
         ["인증", "GET /api/oauth/{google,naver,kakao}·callback", "소셜 로그인 — state·nonce 검증 후 USER JWT + 이름·provider를 해시로 전달"],
         ["관리자", "POST /api/admin/login", "ADMIN_EMAIL·ADMIN_PASSWORD 대조 — 5회 실패 15분 잠금, ADMIN JWT"],
         ["공고", "GET /api/jobs", "fit·distance 계산 포함 목록(인증 사용자)"],
         ["여정", "POST /api/gap · /rewrite · /interview/score", "갭 분석 · 리라이팅 · 면접 채점(스텁 계약)"],
         ["관리자", "GET/POST/PATCH/DELETE /api/admin/**", "통계 · 공고 CRUD · 회원 · 권한"],
         ["관리자", "POST /api/admin/collect", "수집 실행 — 소스별 성공/실패·건수 반환(ADMIN 전용, TEST_ADMIN 403)"],
         ["기타", "GET /api/health · /health · /healthz", "배포 헬스 체크"]],
        widths=[12, 40, 48], align=["C", "L", "L"])

    d.h1("4. 인증 · 권한 설계")
    d.table(["구분", "USER", "TEST_ADMIN", "ADMIN"],
        [["발급 경로", "이메일·소셜·체험 로그인", "테스트 관리자 버튼", "ADMIN_EMAIL·ADMIN_PASSWORD 또는 지정 계정"],
         ["토큰 비밀키", "USER_JWT_SECRET", "USER_JWT_SECRET", "ADMIN_JWT_SECRET(분리)"],
         ["관리자 화면", "403", "읽기 전용", "전체"],
         ["쓰기 요청", "본인 여정만", "서버 403", "전체 CRUD"]],
        widths=[20, 26, 26, 28], align=["L", "L", "L", "L"])
    d.bullets(["권한 경계는 `deps.require_admin_view` 단일 지점에서 서버가 강제 — 프런트 라우트 가드는 보조",
               "관리자 로그인 실패는 프로세스 메모리에 누적, 5회 초과 시 15분 잠금(429)",
               "소셜 로그인 신규 회원은 users에 자동 생성 — 관리자 콘솔 회원 목록에 즉시 표시"])

    d.h1("5. 화면 · 디자인 설계")
    d.bullets(["디자인 토큰: navy #0f1033 · suit #26286a · coral #ff5a3c · mint #19d3a2 — Space Grotesk + Pretendard",
               "공통: JourneyBar(남은 점수·4단계 진행) · SourceBadge(수집원 표기) · 반응형 드로어",
               "여정 흐름: Match(카드·필터·스크랩) → Gap(커버리지 링·플랜) → Rewrite(diff·수락) → Rehearse(채팅 채점) → Journey(Pick Score 추이)",
               "Mock 모드: VITE_API_BASE_URL 비면 data/mock.js — 데모(Netlify)와 실 API 동작 분리"])
    return d


def output_03() -> Document:
    d = new_doc("03", "구현 산출물", "3단계 구현", "2026.11.30 ~ 12.09")

    d.h1("1. 구현 범위")
    d.p("설계 산출물 기준으로 프런트엔드(React SPA)·백엔드(FastAPI)·수집기(공식 API 어댑터 6종)·관리자 콘솔을 구현했다. Gemini 연동은 API 계약 스텁으로 두고, 화면에는 스텁 표기를 노출해 구현 상태를 명확히 한다.")

    d.h1("2. 수집기 구현 (backend/app/collectors.py)")
    d.bullets(["소스별 어댑터 6종: 사람인·워크넷·HRD-Net·나라일터·서울 열린데이터·경기 잡아바 — JSON/XML 응답을 공통 Job 스키마로 변환",
               "격리: 소스별 try/except — 한 소스 오류·키 미설정이어도 나머지 수집 진행, 소스별 결과 메시지 반환",
               "정규화: DEV_RE/NEG_RE로 개발직 필터, 지역·마감일 파싱, TECH_TERMS+한글 별칭으로 요구 역량 추출(최대 10개)",
               "적재: external_id 기준 배치 dedupe → DB 조회 후 update/insert. 반복 실행에도 행 수가 수렴(멱등)",
               "한계: 소스 순차 실행, 행 단위 upsert(N+1) — bulk upsert와 스케줄러는 2차 과제"])
    d.h2("2.1 실제 API 응답 프로브")
    d.p("문서대로 짠 파서가 실제 호출에서 실패해, **실제 응답을 먼저 관찰**하고 필드를 재매핑했다.")
    d.table(["수집원", "문서 가정", "실제 확인", "조치"],
        [["나라일터", "XML 응답·구 필드명", "JSON — recrutPbancTtl·pbancEndYmd·srcUrl", "JSON 파서로 재작성, 지역 코드 workRgnLst 필터"],
         ["서울 일자리", "GetJobInfo 서비스", "ERROR-500 → recMntList가 실제 서비스(39,325건)", "서비스명·필드 매핑 교체"],
         ["경기 잡아바", "포털 검색 키워드", "GGJOBABARECRUSTM — head+row 구조 464,399건", "KEY 파라미터 + row 필드 매핑"]],
        widths=[16, 24, 32, 28], align=["L", "L", "L", "L"])
    d.h2("2.2 오탐 필터")
    d.bullets(["'홀서버'(서버 매칭)·'금형개발'·'제품개발'·'시스템창호'가 개발직으로 수집되는 오탐 확인",
               "복합 긍정 패턴(개발·엔지니어·SW·프로그래머+IT 접두) + 비IT 차단 목록으로 정제 — 363건 → 30건",
               "스킬 추출: 'C'가 React의 'c'에 부분 일치하던 것을 단어 경계 토큰으로 수정, 자바·스프링 등 한글 별칭 추가"])

    d.h1("3. 백엔드 구현 (backend/app)")
    d.bullets(["인증: 회원가입·로그인(PBKDF2 해시), 체험 로그인, OAuth 3사(state 쿠키 CSRF 검증, 신규 회원 자동 생성)",
               "권한: deps.require_admin_view — /api/admin/** 쓰기에서 USER·TEST_ADMIN 403, JWT 시크릿 USER/ADMIN 분리",
               "관리자 로그인: access_key → 이메일·비밀번호 방식으로 교체, 실패 누적 5회 → 15분 잠금",
               "jobs API: fit = 요구역량 ∩ 보유역량 / 요구역량, distance = CUTOFF(80) - fit을 쿼리 시점 계산",
               "DB 마이그레이션: 기동 시 컬럼 추가 ALTER + external_id 없는 레거시 시드 정리"])

    d.h1("4. 프런트엔드 구현 (frontend/src)")
    d.bullets(["Match: SourceBadge(나라일터·서울·경기 색 구분), 필터 지역 서울·경기·인천 + 직무 AI·개발·데이터(제목·스킬 키워드 분류), 카드 flex 높이 정렬·제목 2줄 후 전체 표시",
               "신규 사용자 실제 동작: 문서·스크랩·보유 역량 없으면 Pick Score·구성요소 0으로 시작 — 가짜 시드 제거, API 빈 목록 시 Mock 폴백 금지",
               "소셜 로그인 표시: 콜백 해시의 name·provider를 세션에 저장해 헤더에 '이름 · Google' 표시, Journey 제목에 실명 반영",
               "관리자 콘솔: 통계·공고 CRUD·회원 권한·수집 관리 탭(실행 버튼·소스별 결과·총 건수)"])

    d.h1("5. 검증")
    d.table(["구분", "방법", "결과"],
        [["수집", "실제 키로 collect_all 로컬 실행(임시 SQLite)", "나라일터 3 · 서울 27 · 경기 63 — 93건, deadline·url·skills 정상"],
         ["권한", "로컬 서버에서 401(키 불일치) · 토큰 발급 · TEST_ADMIN 403 확인", "3종 권한 경계 정상"],
         ["화면", "프런트 빌드 + 페이지 렌더 확인", "npm run build 통과, 소스 배지·정렬·0점 시작 확인"],
         ["테스트", ".venv/Scripts/python -m pytest -q", "19건 통과(임시 SQLite)"]],
        widths=[14, 44, 42], align=["C", "L", "L"])

    d.h1("6. 트러블슈팅")
    d.table(["문제", "원인", "해결"],
        [["GetJobInfo가 ERROR-500", "문서상 서비스명과 실제 불일치", "서비스 프로브로 recMntList 재발견 후 매핑"],
         ["비IT 공고 대량 오탐", "단어 단독 매칭·직무명 미검사", "복합 패턴 + NEG_RE 차단, 제목·직종 기준 판별"],
         ["환경 변수 적용 안 됨(503)", "컨테이너 시작 시 주입 — 저장 후 미재배포", "재배포 절차·에러 구분(503 미설정 vs 401 불일치)"],
         ["관리자 키 입력 불편", "access_key 단일 문자열 방식", "ADMIN_EMAIL·ADMIN_PASSWORD 계정 방식으로 교체"]],
        widths=[28, 30, 42], align=["L", "L", "L"])
    return d


def output_04() -> Document:
    d = new_doc("04", "배포 산출물", "4단계 배포", "2026.12.10 ~ 12.17")

    d.h1("1. 배포 구성")
    d.table(["대상", "플랫폼 / URL", "설정"],
        [["API", "Render Web Service — jobpick-api.onrender.com", "render.yaml, Python 런타임, /api/health 헬스 체크"],
         ["프런트(운영)", "Render Static Site — jobpick.onrender.com", "rootDir frontend, SPA rewrite, NODE_VERSION"],
         ["프런트(데모)", "Netlify — jobpick.netlify.app", "netlify.toml, npm ci && npm run build"],
         ["쇼케이스·발표", "GitHub Pages — fsclass-n.github.io/jobpick", "index.html(포트폴리오), present.html, .nojekyll, assets/"]],
        widths=[18, 44, 38], align=["L", "L", "L"])
    d.bullets(["GitHub Secrets 0개 정책: Netlify·Render가 GitHub 연동으로 직접 빌드, 비밀값은 각 플랫폼 대시보드에만 등록",
               "환경 변수는 컨테이너 시작 시 주입 — 키 추가·변경 후 재배포 필요(503 미설정 사례로 문서화)",
               "운영 DB는 TiDB Cloud(PyMySQL + TLS) — 로컬 검증은 임시 SQLite로 분리"])

    d.h1("2. 환경 변수")
    d.table(["구분", "변수", "비고"],
        [["인증", "USER_JWT_SECRET · ADMIN_JWT_SECRET", "서로 다른 값 필수"],
         ["관리자", "ADMIN_EMAIL · ADMIN_PASSWORD", "관리자 로그인 계정"],
         ["OAuth", "GOOGLE/NAVER/KAKAO_CLIENT_ID · _CLIENT_SECRET", "설정된 제공자만 버튼 활성"],
         ["수집", "DATA_GO_KR_API_KEY · SEOUL_OPEN_API_KEY · GG_DATA_API_KEY", "실제 수집 동작 확인된 3종"],
         ["수집(대기)", "SARAMIN_ACCESS_KEY · WORK24_API_KEY", "승인·기관 신청 후 자동 활성화"],
         ["프런트", "VITE_API_BASE_URL", "비우면 Mock 체험 모드"]],
        widths=[16, 44, 40], align=["C", "L", "L"])

    d.h1("3. CI/CD")
    d.bullets([".github/workflows/deploy.yml — 경로 필터로 변경 영역만 검증: frontend 빌드 / backend 컴파일·Docker 빌드·기동·헬스 체크",
               "Render·Netlify는 플랫폼 Git 연동 자동 배포 — Actions는 배포가 아닌 검증 게이트",
               "발표 자산: PPTX · 온라인 발표(present.html) · GitHub Pages 포트폴리오(10분 영상 큰 화면·3분 하이라이트·챕터 이동)"])

    d.h1("4. 운영 점검")
    d.table(["항목", "방법", "결과"],
        [["헬스", "curl /api/health", "200"],
         ["관리자 로그인", "환경 변수 계정으로 로그인", "토큰 발급 — 초기 503(미주입) → 재배포 후 정상"],
         ["수집", "관리자 콘솔 수집 관리 → 수집 실행", "소스별 건수 표시, 운영 DB 93건 적재"],
         ["매칭 화면", "일반 사용자 로그인 → /match", "실데이터 카드·소스 배지·필터 동작"],
         ["소셜 로그인", "Google OAuth 콜백", "USER 토큰 발급, 헤더에 실명 표시"],
         ["콜드 스타트", "첫 접속 지연 확인", "무료 플랜 최대 1분 — 시연 전 warm-up으로 운영"]],
        widths=[16, 34, 50], align=["C", "L", "L"])
    return d


def output_05() -> Document:
    d = new_doc("05", "피드백·회고 산출물", "5단계 피드백", "2026.12.18 ~ 12.21")

    d.h1("1. 피드백 수행 내역")
    d.bullets(["10분 발표 리허설과 질의응답 준비(아키텍처·권한 모델·한계에 대한 예상 질문 정리)",
               "구현 범위 재점검: 구현(수집·정규화·매칭·권한)과 스텁(Gemini 리라이팅·면접 평가)을 문서·화면에 명시",
               "README를 면접 대비 버전으로 재작성하고 저장소 About 정비",
               "진행일지·산출물 문서 완성 및 PDF 변환(본 문서 패키지)"])

    d.h1("2. 회고")
    d.h2("2.1 잘된 점")
    d.bullets(["공식 API 어댑터 + external_id upsert로 재수집에도 안정적인 수집 파이프라인 확보",
               "서버가 지키는 3단계 권한 모델 — 프런트 가드와 별개로 /api/admin/**에서 강제",
               "API 계약 스텁 우선 설계로 AI 연동 전에 프런트·발표를 병행 진행",
               "실제 응답 프로브로 문서 불일치를 바로잡아 실데이터 93건 수집 검증",
               "발표 자산(PPTX·온라인 발표·영상·쇼케이스)까지 실사용 가능한 형태로 완성"])
    d.h2("2.2 아쉬운 점·한계")
    d.bullets(["Gemini 미연동 — 리라이팅·면접 평가는 스텁 응답",
               "수집 스케줄러 부재 — 관리자 수동 실행, 소스 순차 호출·행 단위 upsert(N+1)",
               "자동화 테스트 부족 — 수집기·정규화 단위 테스트 보강 필요",
               "여정 데이터는 브라우저 세션 저장 — 기기 간 동기화 미지원"])

    d.h1("3. 향후 과제 (2차 이터레이션)")
    d.table(["#", "과제", "내용"],
        [["1", "수집 스케줄러", "Render Cron Job으로 /api/admin/collect 주기 호출, 수집 결과 기록"],
         ["2", "Gemini 실연동", "리라이팅·면접 평가 엔진 교체, 스키마 강제·재시도 설계"],
         ["3", "사람인·워크넷 활성화", "키 발급 후 채널 검증 — 수집량 확대"],
         ["4", "여정 영속화", "스크랩·보유 역량·자소서를 서버 저장으로 전환(기기 간 동기화)"],
         ["5", "테스트 강화", "수집기 픽스처 테스트·bulk upsert·성능 개선"]],
        widths=[8, 24, 68], align=["C", "L", "L"])

    d.h1("4. 산출물 패키지")
    d.table(["산출물", "위치"],
        [["진행일지 1~5단계 (HWPX · PDF)", "docs/프로젝트_진행일지_*.hwpx · docs/pdf/"],
         ["산출물 5종 (HWPX · PDF)", "docs/산출물/*.hwpx · docs/pdf/"],
         ["발표자료(PPTX) · 온라인 발표", "docs/프로젝트_발표자료.pptx · present.html"],
         ["발표 영상 · 대본", "docs/video/ — 10분 본편 · 3분 하이라이트"],
         ["포트폴리오(GitHub Pages)", PORTFOLIO],
         ["요구사항 · 발표 구성 · 작업 기록", "docs/산출물/*.md · docs/md/"]],
        widths=[40, 60], align=["L", "L"])
    return d


OUTPUTS = {"01_기획분석_산출물.hwpx": output_01, "02_설계_산출물.hwpx": output_02, "03_구현_산출물.hwpx": output_03,
           "04_배포_산출물.hwpx": output_04, "05_피드백_산출물.hwpx": output_05}


# ============================================================================ 3. 한글 저장 · PDF · 검수
def hwp_app():
    import win32com.client as win32

    h = win32.Dispatch("HWPFrame.HwpObject")
    h.RegisterModule("FilePathCheckDLL", "FilePathCheckerModule")
    h.XHwpWindows.Item(0).Visible = False
    return h


def hwpx_text(path: Path) -> str:
    xml = zipfile.ZipFile(path).read("Contents/section0.xml").decode("utf-8")
    xml = re.sub(r"<hp:(header|footer)\b.*?</hp:\1>", "", xml, flags=re.S)
    return " ".join(html.unescape(t) for t in re.findall(r"<hp:t>([^<]*)</hp:t>", xml))


def orphan_headings(pdf: Path) -> list[str]:
    """쪽의 마지막 본문 블록이 제목(11pt 이상)이면 = 제목만 쪽 하단에 남은 것"""
    import fitz

    found = []
    doc = fitz.open(pdf)
    for page in list(doc)[:-1]:
        h = page.rect.height
        blocks = [b for b in page.get_text("dict")["blocks"] if b.get("lines") and 60 < b["bbox"][1] < h - 55]
        if not blocks:
            continue
        last = max(blocks, key=lambda b: b["bbox"][3])
        spans = [sp for ln in last["lines"] for sp in ln["spans"] if sp["text"].strip()]
        if spans and max(sp["size"] for sp in spans) >= 10.9:
            found.append(re.sub(r"\s+", " ", "".join(sp["text"] for sp in spans)).strip())
    return found


def verify() -> bool:
    import fitz  # PyMuPDF

    norm = lambda s: re.sub(r"\s+", "", s)
    ok = True
    targets = [DOCS / n for n in JOURNAL] + [OUT_DIR / n for n in OUTPUTS]
    print(f"{'파일':40} {'쪽':>3} {'본문 일치':>9}  글꼴")
    for src in targets:
        pdf = PDF_DIR / (src.stem + ".pdf")
        if not src.exists() or not pdf.exists():
            print("누락:", src.name)
            ok = False
            continue
        doc = fitz.open(pdf)
        pdf_text = norm("".join(p.get_text() for p in doc))
        tokens = [norm(t) for t in re.split(r"\s{2,}| ", hwpx_text(src)) if len(norm(t)) >= 2]
        missing = [t for t in tokens if t not in pdf_text]
        match = 100 * (1 - len(missing) / max(len(tokens), 1))
        fonts = sorted({f[3].split("+")[-1] for p in doc for f in p.get_fonts()})
        bad_fonts = [f for f in fonts if not f.startswith(("MalgunGothic", "Consolas"))]
        blank = [i + 1 for i, p in enumerate(doc) if len(p.get_text().strip()) < 30]
        orphans = orphan_headings(pdf)
        status = "OK" if match >= 99.5 and not bad_fonts and not blank and not orphans else "확인 필요"
        ok &= status == "OK"
        print(f"{src.name:40} {doc.page_count:>3} {match:8.1f}%  {', '.join(fonts)}  {status}"
              + (f" | 빈 쪽 {blank}" if blank else "") + (f" | 하단 제목 {orphans}" if orphans else "")
              + (f" | 누락 예: {missing[:3]}" if missing else ""))
    return ok


def main() -> None:
    if "--verify" not in sys.argv:
        PDF_DIR.mkdir(exist_ok=True)
        for name, rows in JOURNAL.items():
            fill_journal(TEMPLATES / name, DOCS / name, rows)
        tmp = Path(tempfile.mkdtemp())
        h = hwp_app()

        def save(src, dst):
            assert h.Open(str(src), "HWPX", "forceopen:true"), f"열기 실패: {src.name}"
            assert h.SaveAs(str(dst), "HWPX", ""), f"저장 실패: {dst.name}"
            assert h.SaveAs(str(PDF_DIR / (dst.stem + ".pdf")), "PDF", ""), f"PDF 실패: {dst.name}"
            pages = h.PageCount
            h.Clear(1)
            return pages

        try:
            pending = list(OUTPUTS)
            for attempt in range(4):   # 1차 배치 → 하단 제목 검사 → 해당 제목 앞 쪽 나눔 후 재배치
                for name in pending:
                    OUTPUTS[name]().save(TEMPLATES / "산출물_빈양식.hwpx", tmp / name)
                    print("saved", name, "pages", save(tmp / name, OUT_DIR / name), f"(배치 {attempt + 1}차)")
                retry = []
                for name in pending:
                    orphans = orphan_headings(PDF_DIR / (Path(name).stem + ".pdf"))
                    heads = OUTPUTS[name]().headings()
                    new = {hd for hd in heads for o in orphans if re.sub(r"\s+", "", hd) == re.sub(r"\s+", "", o)}
                    if new - BREAKS.setdefault(name[:2], set()):
                        BREAKS[name[:2]] |= new
                        retry.append(name)
                        print("  쪽 나눔 추가:", name, sorted(new))
                pending = retry
                if not pending:
                    break
            for name in JOURNAL:
                print("saved", name, "pages", save(DOCS / name, DOCS / name))
        finally:
            h.Quit()
            shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(0 if verify() else 1)


if __name__ == "__main__":
    main()
