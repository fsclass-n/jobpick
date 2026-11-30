# -*- coding: utf-8 -*-
import os, sys
from scenes import SCENES
SL = {1:"표지",2:"WHY",3:"WHAT",4:"ARCHITECTURE",5:"TECH STACK",6:"CORE ① 수집",7:"CORE ② 알고리즘",8:"AUTH & SECURITY",9:"USER FLOW",10:"UI/UX",11:"ADMIN",12:"DEVOPS",13:"TROUBLESHOOTING",14:"DOCS",15:"RETROSPECTIVE",16:"Q&A"}
ACT = {
 "d01":"운영 사이트 홈 · 덱 카드로 커서 이동 → 테두리 강조",
 "d02":"덱 카드 오른쪽 드래그(PICK) → 패스 → 되돌리기 → 키보드 방향키 → Pick 2회 → '역량 커버리지' 강조",
 "d03":"헤더 '로그인 · 시작하기' → 진입 방법 4가지 훑기 → '샘플 데이터로 바로 체험'",
 "d04":"공고 매칭 → 필터 '서울' → 정렬 '마감임박순' → '적합도순' → 카드 선택 → 레이더 강조",
 "d05":"갭 로드맵 → 역량 막대 훑기 → '완료 → 점수 반영' → 점수 표시 강조",
 "d06":"리라이팅 → 문항 2 → '수락 → 적합도 반영' → '되돌리기'",
 "d07":"모의면접 → '현업 팀장' → 답변 입력 → '제출'",
 "d08":"계정 메뉴 → '내 여정' → Pick Score 링",
 "d09":"/admin 직접 접속 → 403 · 관리자 권한이 필요합니다 (일반 사용자 차단)",
 "d10":"로그아웃 → 로그인 화면 → '테스트 관리자 로그인' (같은 화면, 메뉴가 관리자 콘솔 하나)",
 "d11":"모니터링 탭 · 줄무늬 읽기 전용 띠 강조 · 지표 카드 3개",
 "d12":"공고 관리 탭 · 꺼진 '공고 등록'·'삭제' 버튼 강조 (서버 403 설명)",
 "d13":"수집 관리 탭 · 대상 6종 · 꺼진 '수집 실행'",
 "c01":"권한 비교표 (일반 사용자 / 테스트 관리자 / 실제 관리자)",
 "d14":"로컬 환경 · 관리자 이메일 로그인 → 회원 관리 → 가짜 계정 권한 USER → TEST_ADMIN",
 "d15":"jobpick-api.onrender.com/docs 스크롤 (auth → admin → journey)",
 "d16":"GitHub Actions 최근 실행 (초록 체크)",
}
mm=lambda t:f"{t//60:02d}:{t%60:02d}"
out=["# jobpick 10분 영상 — 대본·동선·연출 가이드","",
"`jobpick_final.mp4`(10:00, 1920×1080, 30fps)의 실제 장면 정의입니다. 발표자는 **김모란**이며 합성 음성(`ko-KR-HyunsuMultilingualNeural`, 문장 사이 0.35초 쉼, −16 LUFS)으로 제작했습니다.",
"장면 시간·대본·태그의 단일 기준은 `tools/scenes.py`이고, 이 문서는 그 정의에서 생성했습니다.","",
"## 타임라인","","| 시간 | 구간 | 화면 / 동작 | 화면 태그 |","|---|---|---|---|"]
for sid,s,d,kind,src,label,tag,sents in SCENES:
    scr = f"PPT {src}장 · {SL[src]}" if kind in("slide",) else ("PPT 14장 → 브라우저 크로스페이드 (말 없음)" if kind=="trans" else ACT[sid])
    out.append(f"| {mm(s)}–{mm(s+d)} | {label} | {scr} | {tag or '—'} |")
out+=["","## 장면별 대본 (김모란)",""]
for sid,s,d,kind,src,label,tag,sents in SCENES:
    if not sents: continue
    title = f"PPT {src}장 · {SL[src]}" if kind=="slide" else ACT[sid].split(" · ")[0].split(" → ")[0]
    out.append(f"### {mm(s)}–{mm(s+d)} · {sid} · {label}")
    out.append(f"- 화면: {f'PPT {src}장 · {SL[src]}' if kind=='slide' else ACT[sid]}")
    if tag: out.append(f"- 자막 태그: `{tag}`")
    out.append("- 대본:")
    for t in sents: out.append(f"  - {t}")
    out.append("")
out+=["## 비교 설명 포인트 (일반 사용자 vs 테스트 관리자)","",
"| 장면 | 일반 사용자 | 테스트 관리자 |","|---|---|---|",
"| 로그인 | `샘플 데이터로 바로 체험` (가입 불필요) | `테스트 관리자 로그인` 버튼 (같은 로그인 화면) |",
"| 보이는 메뉴 | 공고 매칭 · 갭 로드맵 · 리라이팅 · 모의면접 | 관리자 콘솔 하나 |",
"| `/admin` | 403 · 관리자 권한이 필요합니다 | 모니터링·공고·회원·수집 4개 탭 조회 |",
"| 데이터 변경 | 본인 학습 상태만 | 전부 비활성 + 서버 403 (읽기 전용 띠 표시) |","",
"실제 관리자(ADMIN)는 개인정보 보호를 위해 운영이 아닌 **로컬 환경의 가짜 계정**으로 시연했습니다."]
dst=sys.argv[1]
open(os.path.join(dst,'영상_대본_및_연출가이드.md'),'w',encoding='utf-8').write("\n".join(out)+"\n")
print(len(out),'lines')
