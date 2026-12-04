import { useState } from 'react'
import { Link } from 'react-router-dom'
import { RoleBadge } from '../components/Layout'
import { Btn, Chip, Icon, Reveal } from '../components/ui'

const PAGE = 'https://fsclass-n.github.io/jobpick'

const Ic = {
  play: (c = 'h-5 w-5') => <svg viewBox="0 0 24 24" className={c} fill="currentColor" aria-hidden><path d="M8 5.5v13a1 1 0 0 0 1.52.86l10.3-6.5a1 1 0 0 0 0-1.72L9.52 4.64A1 1 0 0 0 8 5.5Z" /></svg>,
  chev: (c = 'h-4 w-4') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d="m6 9 6 6 6-6" /></svg>,
  warn: (c = 'h-5 w-5') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d="M12 9v4m0 4h.01M10.3 3.9 2.5 17.5A2 2 0 0 0 4.2 20.5h15.6a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z" /></svg>,
  cap: (c = 'h-5 w-5') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d="m12 4 10 5-10 5L2 9l10-5Z" /><path d="M6 11.5V16c0 1.5 2.7 3 6 3s6-1.5 6-3v-4.5" /><path d="M22 9v5" /></svg>,
  bolt: (c = 'h-4 w-4') => <svg viewBox="0 0 24 24" className={c} fill="currentColor" aria-hidden><path d="M13 2 4.5 13.5H11L9.8 22l8.7-11.5H12L13 2Z" /></svg>,
  doc: (c = 'h-6 w-6') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z" /><path d="M14 3v5h5M9 13h6M9 17h4" /></svg>,
  target: (c = 'h-6 w-6') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden><circle cx="12" cy="12" r="8.5" /><circle cx="12" cy="12" r="4.5" /><circle cx="12" cy="12" r="1" fill="currentColor" /></svg>,
  pen: (c = 'h-6 w-6') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d="m14.5 5.5 4 4L8 20H4v-4L14.5 5.5Z" /><path d="m12.5 7.5 4 4" /></svg>,
  mic: (c = 'h-6 w-6') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden><rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5 11a7 7 0 0 0 14 0M12 18v3" /></svg>,
  flag: (c = 'h-6 w-6') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d="M5 21V4m0 1h12l-2.5 4L17 13H5" /></svg>,
  shield: (c = 'h-6 w-6') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d="M12 3 5 5.5v5.2c0 4.5 3 8 7 10.3 4-2.3 7-5.8 7-10.3V5.5L12 3Z" /><path d="m9 11.5 2.3 2.3L15.5 9.5" /></svg>,
  db: (c = 'h-6 w-6') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden><ellipse cx="12" cy="5.5" rx="7.5" ry="3" /><path d="M4.5 5.5v13c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3v-13" /><path d="M4.5 12c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3" /></svg>,
  chart: (c = 'h-6 w-6') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden><path d="M4 20V10M10 20V4M16 20v-6M22 20H2" /></svg>,
  gh: (c = 'h-5 w-5') => <svg viewBox="0 0 24 24" className={c} fill="currentColor" aria-hidden><path d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.7c-2.8.6-3.4-1.3-3.4-1.3-.4-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.4 1.1 3 .8.1-.6.3-1.1.6-1.3-2.2-.3-4.6-1.1-4.6-5 0-1.1.4-2 1-2.7-.1-.3-.4-1.3.1-2.7 0 0 .8-.3 2.8 1a9.6 9.6 0 0 1 5 0c1.9-1.3 2.8-1 2.8-1 .5 1.4.2 2.4.1 2.7.6.7 1 1.6 1 2.7 0 3.9-2.4 4.7-4.6 5 .4.3.7.9.7 1.8V21c0 .3.2.6.7.5A10 10 0 0 0 12 2Z" /></svg>,
  ext: (c = 'h-4 w-4') => <svg viewBox="0 0 24 24" className={c} fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d="M14 4h6v6M20 4 11 13M9 5H7a3 3 0 0 0-3 3v9a3 3 0 0 0 3 3h9a3 3 0 0 0 3-3v-2" /></svg>,
}

const QUICK_STEPS = [
  {
    image: '/images/guide/login.jpg',
    alt: '로그인 화면 — 체험 시작과 소셜 로그인',
    title: '로그인 · 체험으로 바로 시작',
    body: '가입 없이 "체험으로 시작" 한 번이면 바로 사용할 수 있습니다. 이메일 로그인은 아무 이메일이나 입력하면 데모 세션이 열리고, Google · Naver · Kakao 소셜 로그인도 지원합니다. 관리자 화면은 "테스트 관리자로 보기"로 읽기 전용 체험이 가능합니다.',
    points: ['체험 시작: 별도 계정 없이 바로 데모 세션', 'Google · Naver · Kakao 소셜 로그인 지원', '테스트 관리자: 관리자 콘솔 전체 조회(변경은 차단)'],
  },
  {
    image: '/images/guide/match.jpg',
    alt: '공고 매칭 — 오늘의 공고 스와이프 덱',
    title: '공고를 넘기고 마음에 드는 자리를 Pick',
    body: '오늘의 공고 덱에서 카드를 끌거나 버튼으로 넘깁니다. 수집원 배지로 출처를 확인하고, 마음에 드는 공고는 Pick(스크랩)으로 보관합니다. 잘못 넘긴 카드는 되돌리기로 다시 가져올 수 있습니다.',
    points: ['드래그 · 버튼 · 키보드로 카드 넘기기', '지역 · 직무 필터로 조건에 맞는 공고만', 'Pick한 공고는 Match 목록과 내 여정에 저장'],
  },
  {
    image: '/images/guide/gap.jpg',
    alt: '갭 로드맵 — 적합도 분석과 부족 역량',
    title: '갭 로드맵으로 합격까지의 거리 확인',
    body: 'Pick한 공고의 요구 역량과 내 프로필을 비교해 적합도와 부족한 역량을 보여 줍니다. 적합도 링과 역량별 커버리지로 지금 어디까지 왔는지, 무엇을 더 준비해야 하는지 한눈에 볼 수 있습니다.',
    points: ['공고 요구 역량 vs 내 보유 역량 비교', '적합도 점수와 역량 커버리지 시각화', '부족한 역량별 다음 행동 로드맵'],
  },
  {
    image: '/images/guide/rewrite.jpg',
    alt: '리라이팅 스튜디오 — 자기소개서 다듬기',
    title: '리라이팅 · 모의면접으로 준비하고 여정에서 점수 확인',
    body: '리라이팅 스튜디오와 모의면접은 현재 스텁 단계로, AI 연동 전 화면과 데이터 흐름을 미리 체험할 수 있습니다. 각 단계의 결과는 Pick Score(적합도 50 + 역량 커버리지 30 + 면접 준비도 20)로 합산되어 내 여정에서 확인합니다.',
    points: ['Rewrite · Rehearse는 스텁 — 실제 AI 채점 아님', 'Pick Score 3요소가 내 여정에서 통합 관리', '단계를 진행할수록 합격선(80점)에 가까워집니다'],
  },
]

const PIPELINE = [
  { icon: Ic.doc, label: 'Match', desc: '공고 덱 · Pick' },
  { icon: Ic.target, label: 'Gap', desc: '역량 갭 로드맵' },
  { icon: Ic.pen, label: 'Rewrite', desc: '자소서 리라이팅' },
  { icon: Ic.mic, label: 'Rehearse', desc: '모의면접' },
  { icon: Ic.flag, label: 'Journey', desc: 'Pick Score 통합' },
]

const ROLES = [
  {
    role: 'USER',
    title: '구직자',
    body: '체험·이메일·소셜 로그인으로 진입하는 일반 사용자입니다. 공고 덱, Pick 스크랩, 갭 로드맵, 리라이팅·모의면접 스텁, 내 여정까지 서비스 전 과정을 사용합니다.',
    points: ['공고 탐색 · Pick · 스크랩', '갭 로드맵 · Pick Score 추적'],
  },
  {
    role: 'TEST_ADMIN',
    title: '테스트 관리자',
    body: '로그인 페이지의 "테스트 관리자로 보기"로 진입하는 읽기 전용 관리자입니다. 관리자 콘솔의 모든 화면을 조회할 수 있지만 생성·수정·삭제는 서버에서 403으로 차단됩니다.',
    points: ['관리자 콘솔 전체 조회', '데이터 변경 요청은 서버가 차단'],
  },
  {
    role: 'ADMIN',
    title: '운영 관리자',
    body: '서버 환경 변수의 관리자 이메일·비밀번호로만 진입하는 정식 관리자입니다. 회원·공고 전체 CRUD와 공고 수집 파이프라인 수동 실행 권한을 가집니다.',
    points: ['회원 · 공고 · 수집 이력 관리', '5회 로그인 실패 시 15분 잠금'],
  },
]

const TECH = [
  {
    icon: Ic.db,
    title: '오픈 API 6종 수집 파이프라인',
    body: '나라일터 · 서울 일자리플러스 · 경기 잡아바 · 워크넷 · 사람인 · HRD-Net 어댑터가 각기 다른 응답 포맷을 공통 Job 모델로 정규화합니다. (source, external_id) 유니크 키로 중복 수집을 막고 upsert로 갱신합니다.',
  },
  {
    icon: Ic.shield,
    title: '서버가 검증하는 3단계 권한',
    body: '일반 사용자와 관리자 토큰의 서명 키를 분리하고, 테스트 관리자는 백엔드에서 GET만 허용합니다. 관리자 로그인 5회 실패 시 15분 잠금, OAuth state/nonce 검증까지 서버가 최종 판정합니다.',
  },
  {
    icon: Ic.chart,
    title: 'Pick Score = 50 + 30 + 20',
    body: '적합도 50 · 역량 커버리지 30 · 면접 준비도 20의 가중 합산 점수가 네 단계 여정을 하나의 지표로 묶습니다. 각 단계의 진행이 점수에 반영되며 합격선 80을 기준으로 남은 거리를 보여 줍니다.',
  },
  {
    icon: Ic.pen,
    title: 'AI는 스텁, 판정은 규칙 코드',
    body: 'Rewrite·Rehearse의 AI 채점은 아직 Gemini를 연결하지 않은 스텁입니다. 규칙 기반 점수와 표준 응답으로 API 계약을 먼저 확정하고, UI에는 "스텁" 배지를 붙여 실제 기능처럼 보이지 않게 했습니다.',
  },
  {
    icon: Ic.cap,
    title: '수집부터 배포까지 한 저장소',
    body: 'FastAPI 백엔드, React 19 + Vite + Tailwind v4 프런트엔드, 수집 어댑터, GitHub Pages 쇼케이스·온라인 발표 화면까지 모노레포로 관리합니다. CI는 GitHub Actions가 게이트하고 Netlify · Render가 직접 배포합니다.',
  },
  {
    icon: Ic.bolt,
    title: '문서화와 시연 자산',
    body: '요구사항 명세서, 단계별 진행일지(HWPX·PDF), 발표 PPTX와 10분 시연 영상까지 저장소의 docs/에 함께 있습니다. 쇼케이스 페이지에서 온라인 발표 모드로 슬라이드를 바로 시연할 수 있습니다.',
  },
]

const FAQS = [
  {
    q: '설치 없이 바로 써볼 수 있나요?',
    a: '네, 웹 서비스입니다. 로그인 페이지에서 "체험으로 시작"을 누르거나 아무 이메일이나 입력하면 바로 데모 세션이 열립니다. 이메일 로그인은 비밀번호를 검증하지 않는 프로토타입 방식이니, 실제 개인정보는 입력하지 마세요.',
  },
  {
    q: '공고는 실제 채용 공고인가요?',
    a: '나라일터 · 서울 열린데이터광장 등 공식 오픈 API에서 수집한 실제 공고와 시연용 샘플 데이터가 함께 보입니다. 수집은 관리자가 수동으로 실행하며(자동 스케줄러 없음), 카드의 수집원 배지로 출처를 확인할 수 있습니다.',
  },
  {
    q: '리라이팅·모의면접의 AI 채점은 실제인가요?',
    a: '아닙니다. 두 기능은 스텁 단계로 규칙 기반 표준 응답을 돌려주며, 화면에도 "스텁" 배지를 붙여 두었습니다. AI 연동 전에 화면과 API 계약을 먼저 확정한 설계로, 실제 Gemini 연동은 로드맵에 남아 있습니다.',
  },
  {
    q: '첫 접속이나 첫 클릭이 왜 느린가요?',
    a: '프런트와 API 모두 무료 티어(Render · Netlify)에서 동작해 사용이 없으면 서버가 잠듭니다. 깨어나는 데 최대 1분 정도 걸릴 수 있으니 첫 요청 후 잠시 기다려 주세요. 이후에는 정상 속도로 동작합니다.',
  },
  {
    q: '관리자 화면은 어떻게 보나요?',
    a: '로그인 페이지의 "테스트 관리자로 보기"를 누르면 관리자 콘솔을 읽기 전용으로 체험할 수 있습니다. 데이터 변경 버튼을 눌러도 서버가 403으로 차단하며, 화면 상단에 읽기 전용 모드 안내 배너가 표시됩니다.',
  },
  {
    q: '코드와 설계 문서를 볼 수 있나요?',
    a: 'GitHub 저장소에 프런트엔드 · 백엔드 · 수집 파이프라인 · 배포 설정이 모두 공개되어 있고, README에 아키텍처와 기술적 트레이드오프, docs/에 요구사항·진행일지·발표 자료가 함께 있습니다.',
  },
]

function VideoSection() {
  const [playing, setPlaying] = useState(false)
  return (
    <section id="video" className="scroll-mt-28">
      <div className="tile overflow-hidden p-0">
        {playing ? (
          <video className="aspect-video w-full bg-navy" src={`${PAGE}/assets/video/jobpick_highlight_3min.mp4`} controls autoPlay playsInline />
        ) : (
          <button type="button" onClick={() => setPlaying(true)} className="group relative block aspect-video w-full" aria-label="시연 영상 재생">
            <img src={`${PAGE}/assets/img/thumb-highlight.jpg`} alt="jobpick 시연 영상 미리보기" className="size-full object-cover" loading="lazy" />
            <span className="absolute inset-0 flex items-center justify-center bg-navy/30 transition group-hover:bg-navy/45">
              <span className="flex size-20 items-center justify-center rounded-full bg-tie text-white shadow-2xl transition group-hover:scale-110">{Ic.play('h-8 w-8')}</span>
            </span>
          </button>
        )}
      </div>
      <p className="mt-3 text-center text-xs text-sub">
        3분 하이라이트 — 공고 수집부터 Pick Score까지 실제 동작을 녹화했습니다.{' '}
        <a href={`${PAGE}/present.html`} target="_blank" rel="noreferrer" className="font-semibold text-navy underline decoration-tie/60 underline-offset-2 hover:decoration-tie">온라인 발표 화면</a>{' '}·{' '}
        <a href={PAGE} target="_blank" rel="noreferrer" className="font-semibold text-navy underline decoration-tie/60 underline-offset-2 hover:decoration-tie">쇼케이스(10분 본편)</a>에서 더 볼 수 있습니다.
      </p>
    </section>
  )
}

function StepCard({ step, index }) {
  const even = index % 2 === 0
  return (
    <Reveal className={`flex flex-col gap-6 lg:items-center lg:gap-10 ${even ? 'lg:flex-row' : 'lg:flex-row-reverse'}`}>
      <div className="lg:w-1/2">
        <div className="tile overflow-hidden p-0"><img src={step.image} alt={step.alt} className="w-full" loading="lazy" /></div>
      </div>
      <div className="lg:w-1/2">
        <div className="flex items-center gap-3">
          <span className="num flex size-10 shrink-0 items-center justify-center rounded-full bg-tie text-lg font-bold text-white">{index + 1}</span>
          <h3 className="text-xl font-bold">{step.title}</h3>
        </div>
        <p className="mt-4 text-sm leading-relaxed text-sub">{step.body}</p>
        <ul className="mt-4 space-y-2">
          {step.points.map((p) => (
            <li key={p} className="flex items-start gap-2 text-sm text-sub">
              <span className="mt-0.5 shrink-0 text-[#0b8a68]">{Icon.check('h-4 w-4')}</span>{p}
            </li>
          ))}
        </ul>
      </div>
    </Reveal>
  )
}

function Faq() {
  const [open, setOpen] = useState(0)
  return (
    <div className="space-y-3">
      {FAQS.map((f, i) => (
        <div key={f.q} className="tile overflow-hidden p-0">
          <button type="button" onClick={() => setOpen(open === i ? -1 : i)} aria-expanded={open === i} className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left">
            <span className="flex items-center gap-3 font-semibold"><span className="flex size-7 shrink-0 items-center justify-center rounded-full bg-sky text-xs font-bold text-suit">Q</span>{f.q}</span>
            <span className={`shrink-0 text-sub transition ${open === i ? 'rotate-180' : ''}`}>{Ic.chev()}</span>
          </button>
          {open === i && <p className="border-t border-line px-5 py-4 text-sm leading-relaxed text-sub">{f.a}</p>}
        </div>
      ))}
    </div>
  )
}

export default function Guide() {
  const toc = [
    ['#video', '시연 영상'],
    ['#quickstart', '3분 빠른 시작'],
    ['#journey', 'Pick 여정'],
    ['#roles', '권한 3종'],
    ['#engineering', '기술 하이라이트'],
    ['#faq', 'FAQ'],
  ]
  return (
    <div className="wrap space-y-20 pb-4 pt-10">
      {/* 히어로 */}
      <section className="text-center">
        <p className="kicker flex items-center justify-center gap-2 text-tie"><span className="text-base">{Ic.cap()}</span> 활용 가이드</p>
        <h1 className="mt-3 text-4xl font-extrabold tracking-tight sm:text-5xl">처음이어도, <span className="text-tie">3분</span>이면 충분합니다</h1>
        <p className="mx-auto mt-5 max-w-2xl text-sm leading-relaxed text-sub sm:text-base">
          jobpick은 공식 오픈 API로 모은 채용 공고를 넘기고 고르면서, 합격까지의 거리를 좁혀 가는 커리어 코칭 서비스입니다.
          설치 없이 체험 세션 하나로 공고 덱부터 Pick Score까지 전 과정을 사용해 볼 수 있습니다.
        </p>
        <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
          <Link to="/login" className="inline-flex h-12 items-center gap-2 rounded-full bg-tie px-7 text-sm font-semibold text-white shadow-[0_10px_24px_-10px_rgba(255,90,60,.8)] transition hover:brightness-110">{Ic.bolt()} 지금 바로 체험하기</Link>
          <a href="#video" className="inline-flex h-12 items-center gap-2 rounded-full bg-white px-7 text-sm font-semibold text-navy ring-1 ring-line transition hover:ring-navy">{Ic.play('h-4 w-4')} 시연 영상 보기</a>
        </div>
        <nav className="mt-8 flex flex-wrap items-center justify-center gap-2" aria-label="가이드 목차">
          {toc.map(([href, label]) => (
            <a key={href} href={href} className="rounded-full bg-white px-4 py-1.5 text-sm font-semibold text-sub ring-1 ring-line transition hover:text-navy hover:ring-tie">{label}</a>
          ))}
        </nav>
      </section>

      <VideoSection />

      {/* 3분 빠른 시작 */}
      <section id="quickstart" className="scroll-mt-28">
        <div className="mb-12 text-center">
          <p className="kicker text-tie">Quick Start</p>
          <h2 className="mt-2 text-3xl font-extrabold tracking-tight">3분 빠른 시작</h2>
          <p className="mx-auto mt-3 max-w-xl text-sm text-sub">로그인에서 Pick Score까지, 네 단계면 끝납니다.</p>
        </div>
        <div className="space-y-14">
          {QUICK_STEPS.map((s, i) => <StepCard key={s.title} step={s} index={i} />)}
        </div>
      </section>

      {/* Pick 여정 파이프라인 */}
      <section id="journey" className="scroll-mt-28">
        <div className="tile bg-navy! p-8 text-white sm:p-10">
          <div className="mb-8 text-center">
            <p className="kicker text-mint">Pick Journey</p>
            <h2 className="mt-2 text-3xl font-extrabold tracking-tight">공고에서 합격까지, 다섯 단계</h2>
          </div>
          <ol className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            {PIPELINE.map((s, i) => (
              <li key={s.label} className="relative rounded-3xl bg-white/5 p-5 text-center ring-1 ring-white/10">
                <span className="num absolute left-3 top-3 text-xs font-bold text-mint">{String(i + 1).padStart(2, '0')}</span>
                <span className="mx-auto flex size-12 items-center justify-center rounded-2xl bg-mint/15 text-mint">{s.icon()}</span>
                <p className="num mt-3 font-bold">{s.label}</p>
                <p className="mt-1 text-xs text-white/60">{s.desc}</p>
              </li>
            ))}
          </ol>
          <p className="mt-8 text-center text-sm leading-relaxed text-white/70">
            각 단계의 진행이 <strong className="text-mint">Pick Score(적합도 50 · 역량 커버리지 30 · 면접 준비도 20)</strong>로 합산됩니다.
            점수가 오를수록 합격선 80에 가까워지고, 내 여정에서 남은 거리를 확인할 수 있습니다.
          </p>
        </div>
      </section>

      {/* 권한 3종 */}
      <section id="roles" className="scroll-mt-28">
        <div className="mb-10 text-center">
          <p className="kicker text-tie">Roles</p>
          <h2 className="mt-2 text-3xl font-extrabold tracking-tight">세 가지 권한으로 체험하기</h2>
          <p className="mx-auto mt-3 max-w-xl text-sm text-sub">같은 서비스도 권한에 따라 보이는 화면이 다릅니다. 로그인 페이지에서 세 가지 모두 체험해 볼 수 있습니다.</p>
        </div>
        <div className="grid gap-5 lg:grid-cols-3">
          {ROLES.map((r) => (
            <Reveal key={r.role} className="tile flex flex-col p-6">
              <RoleBadge role={r.role} />
              <h3 className="mt-4 text-lg font-bold">{r.title}</h3>
              <p className="mt-2 flex-1 text-sm leading-relaxed text-sub">{r.body}</p>
              <ul className="mt-4 space-y-1.5 border-t border-line pt-4">
                {r.points.map((p) => (
                  <li key={p} className="flex items-start gap-2 text-xs text-sub">
                    <span className="mt-0.5 shrink-0 text-[#0b8a68]">{Icon.check('h-3.5 w-3.5')}</span>{p}
                  </li>
                ))}
              </ul>
            </Reveal>
          ))}
        </div>
      </section>

      {/* 기술 하이라이트 */}
      <section id="engineering" className="scroll-mt-28">
        <div className="mb-10 text-center">
          <p className="kicker text-tie">Engineering</p>
          <h2 className="mt-2 text-3xl font-extrabold tracking-tight">기술 하이라이트</h2>
          <p className="mx-auto mt-3 max-w-xl text-sm text-sub">화면 뒤에서 일어나는 일들입니다. 어떤 것이 실제 구현이고 어떤 것이 스텁인지도 숨기지 않습니다.</p>
        </div>
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {TECH.map((t) => (
            <Reveal key={t.title} className="tile p-6">
              <span className="flex size-11 items-center justify-center rounded-2xl bg-sky text-suit">{t.icon()}</span>
              <h3 className="mt-4 font-bold">{t.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-sub">{t.body}</p>
            </Reveal>
          ))}
        </div>
        <Reveal className="tile mt-6 flex flex-col items-center gap-4 bg-navy! p-6 text-center text-white sm:flex-row sm:text-left">
          <span className="flex size-12 shrink-0 items-center justify-center rounded-2xl bg-white/10 text-mint">{Ic.gh('h-6 w-6')}</span>
          <div className="flex-1">
            <h3 className="font-bold">전체 소스 코드와 설계 문서가 공개되어 있습니다</h3>
            <p className="mt-1 text-sm text-white/70">README의 아키텍처·트레이드오프부터 docs/의 요구사항 명세서 · 진행일지 · 발표 자료까지 확인할 수 있습니다.</p>
          </div>
          <a href="https://github.com/fsclass-n/jobpick" target="_blank" rel="noreferrer" className="inline-flex h-11 shrink-0 items-center gap-2 rounded-full bg-mint px-6 text-sm font-semibold text-navy transition hover:brightness-105">GitHub 저장소 {Icon.arrow()}</a>
        </Reveal>
      </section>

      {/* 주의사항 + FAQ */}
      <section id="faq" className="scroll-mt-28">
        <div className="mb-8 text-center">
          <p className="kicker text-tie">FAQ</p>
          <h2 className="mt-2 text-3xl font-extrabold tracking-tight">자주 묻는 질문</h2>
        </div>
        <Reveal className="tile mb-6 flex items-start gap-3 border border-amber-200 bg-amber-50 p-5">
          <span className="mt-0.5 shrink-0 text-amber-600">{Ic.warn()}</span>
          <div className="text-sm leading-relaxed text-amber-900">
            <strong className="font-semibold">시연 서버 이용 안내</strong> — 이 서비스는 무료 티어에서 동작해 첫 접속에 최대 1분이 걸릴 수 있습니다.
            공고는 실제 수집 데이터와 샘플 데이터가 섞여 있고, 리라이팅·모의면접의 채점은 스텁입니다. 이메일 로그인은 비밀번호를 검증하지 않으니 실제 비밀번호·개인정보는 입력하지 마세요.
          </div>
        </Reveal>
        <Faq />
      </section>

      {/* 마무리 CTA */}
      <Reveal>
        <section className="tile bg-navy! p-10 text-center text-white">
          <span className="inline-flex text-mint">{Ic.flag('h-8 w-8')}</span>
          <h2 className="mt-4 text-3xl font-extrabold tracking-tight">이제 직접 Pick해 볼 차례입니다</h2>
          <p className="mx-auto mt-3 max-w-lg text-sm leading-relaxed text-white/70">
            체험 세션으로 로그인하고 오늘의 공고를 넘겨 보세요. 마음에 드는 자리 하나를 Pick하는 데 3분이면 충분합니다.
          </p>
          <div className="mt-7 flex flex-wrap items-center justify-center gap-3">
            <Link to="/login" className="inline-flex h-12 items-center gap-2 rounded-full bg-tie px-7 text-sm font-semibold text-white shadow-[0_10px_24px_-10px_rgba(255,90,60,.8)] transition hover:brightness-110">{Ic.bolt()} 체험 시작하기</Link>
            <Link to="/match" className="inline-flex h-12 items-center gap-2 rounded-full bg-white/10 px-7 text-sm font-semibold text-white ring-1 ring-white/20 transition hover:bg-white/20">공고 매칭으로 바로 가기 {Icon.arrow()}</Link>
          </div>
        </section>
      </Reveal>
    </div>
  )
}
