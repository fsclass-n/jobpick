const { chromium } = require('playwright-core')
const path = require('path')
const out = path.join(process.env.TEMP, 'vid', 'card.png')
const html = `<!doctype html><meta charset=utf-8><style>
*{box-sizing:border-box;margin:0;font-family:'Malgun Gothic',sans-serif}
body{width:1920px;height:1080px;background:#F5F5FA;padding:80px 110px;color:#0F1033}
.chip{display:inline-block;background:#FF5A3C;color:#fff;font-weight:700;font-size:22px;padding:8px 22px;border-radius:30px}
h1{font-size:56px;margin:26px 0 38px;font-weight:800}
table{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border-radius:24px;overflow:hidden;border:1px solid #E2E3EF}
th{background:#0F1033;color:#fff;font-size:26px;padding:20px 24px;text-align:left}
th small{display:block;color:#19D3A2;font-size:19px;margin-top:4px}
td{padding:20px 24px;font-size:25px;border-top:1px solid #E2E3EF;color:#666A8A;vertical-align:middle}
td:first-child{font-weight:800;color:#0F1033;width:210px}
.ok{color:#0b8a68;font-weight:700}.no{color:#FF5A3C;font-weight:700}.mid{color:#0F1033;font-weight:700}
tr:nth-child(even) td{background:#F5F5FA}
</style>
<span class=chip>권한 비교</span>
<h1>일반 사용자 vs 테스트 관리자 vs 실제 관리자</h1>
<table>
<tr><th></th><th>일반 사용자<small>USER</small></th><th>테스트 관리자<small>TEST_ADMIN</small></th><th>실제 관리자<small>ADMIN</small></th></tr>
<tr><td>진입 방법</td><td>샘플 체험 · 이메일 · 소셜</td><td>로그인 화면의 버튼</td><td>이메일 + 관리자 비밀번호</td></tr>
<tr><td>보이는 메뉴</td><td>공고 매칭 · 갭 로드맵 · 리라이팅 · 모의면접</td><td>관리자 콘솔 하나</td><td>관리자 콘솔 하나</td></tr>
<tr><td>/admin 접근</td><td class=no>403 차단</td><td class=mid>조회 가능</td><td class=ok>전체 가능</td></tr>
<tr><td>데이터 변경</td><td>본인 학습 데이터만</td><td class=no>읽기 전용 (서버 403)</td><td class=ok>공고 CRUD · 권한 변경</td></tr>
<tr><td>토큰 서명키</td><td>사용자 키</td><td>사용자 키</td><td>관리자 키 · 30분 만료</td></tr>
</table>`
;(async()=>{const b=await chromium.launch({channel:'msedge'});const p=await b.newPage({viewport:{width:1920,height:1080}});await p.setContent(html);await p.waitForTimeout(500);await p.screenshot({path:out});await b.close();console.log('ok')})()
