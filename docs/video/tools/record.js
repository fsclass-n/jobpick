const { chromium } = require('playwright-core')
const path = require('path')
const fs = require('fs')
const TMP = process.env.TEMP
const OUT = path.join(TMP, 'vid', 'rec')
const ONLY = process.env.ONLY || ''
if (!ONLY) fs.rmSync(OUT, { recursive: true, force: true })
fs.mkdirSync(OUT, { recursive: true })
const PROD = 'https://jobpick.onrender.com'
const API = 'https://jobpick-api.onrender.com'
const LOCAL = 'http://localhost:5173'
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

const INIT = () => {
  const boot = () => {
    if (document.getElementById('__cur')) return
    const st = document.createElement('style')
    st.textContent = `#__cur{position:fixed;left:0;top:0;width:40px;height:40px;margin:-20px 0 0 -20px;border-radius:50%;background:rgba(255,214,0,.45);border:2px solid rgba(255,190,0,.95);z-index:2147483647;pointer-events:none;opacity:0;transition:opacity .2s}
    .__ring{position:fixed;width:40px;height:40px;margin:-20px 0 0 -20px;border-radius:50%;border:3px solid #ffd600;z-index:2147483646;pointer-events:none;animation:__ring .5s ease-out forwards}
    @keyframes __ring{from{transform:scale(.6);opacity:1}to{transform:scale(2.2);opacity:0}}
    .__hl{position:fixed;border:3px solid #19D3A2;border-radius:14px;box-shadow:0 0 0 2px rgba(25,211,162,.25);z-index:2147483645;pointer-events:none;opacity:0;animation:__hl var(--d,1.6s) ease-in-out forwards}
    @keyframes __hl{0%{opacity:0}18%{opacity:1}82%{opacity:1}100%{opacity:0}}
    main{min-height:100vh}`
    document.head.appendChild(st)
    const c = document.createElement('div')
    c.id = '__cur'
    document.body.appendChild(c)
    window.addEventListener('mousemove', (e) => { c.style.opacity = 1; c.style.transform = `translate(${e.clientX}px,${e.clientY}px)` }, true)
    window.addEventListener('mousedown', (e) => {
      const r = document.createElement('div')
      r.className = '__ring'
      r.style.left = e.clientX + 'px'
      r.style.top = e.clientY + 'px'
      document.body.appendChild(r)
      setTimeout(() => r.remove(), 600)
    }, true)
  }
  if (document.body) boot()
  else document.addEventListener('DOMContentLoaded', boot)
}

let cur = { x: 640, y: 380 }
async function glide(page, x, y, ms = 700) {
  const n = Math.max(8, Math.round(ms / 16))
  const sx = cur.x, sy = cur.y
  for (let i = 1; i <= n; i++) {
    const t = i / n
    const e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2
    await page.mouse.move(sx + (x - sx) * e, sy + (y - sy) * e)
    await sleep(ms / n)
  }
  cur = { x, y }
}
async function center(loc) {
  await loc.first().scrollIntoViewIfNeeded().catch(() => {})
  const b = await loc.first().boundingBox()
  if (!b) throw new Error('no box')
  return { x: b.x + b.width / 2, y: b.y + b.height / 2, b }
}
async function moveTo(page, loc, ms = 700) {
  const c = await center(loc)
  await glide(page, c.x, c.y, ms)
  return c
}
async function click(page, loc, pause = 700) {
  await moveTo(page, loc)
  await sleep(pause)
  await page.mouse.down()
  await sleep(70)
  await page.mouse.up()
}
async function hl(page, loc, ms = 1700, pad = 6) {
  try {
    const b = await loc.first().boundingBox()
    if (!b) return
    await page.evaluate(([b, ms, pad]) => {
      const d = document.createElement('div')
      d.className = '__hl'
      d.style.cssText = `left:${b.x - pad}px;top:${b.y - pad}px;width:${b.width + 2 * pad}px;height:${b.height + 2 * pad}px;--d:${ms}ms`
      document.body.appendChild(d)
      setTimeout(() => d.remove(), ms + 100)
    }, [b, ms, pad])
  } catch (e) { console.log('hl fail', e.message) }
}

async function runScenes(t0, list) {
  const offs = {}
  for (const [id, dur, fn] of list) {
    const start = (Date.now() - t0) / 1000
    const S = {
      start,
      wait: async (s) => {
        const target = start + s
        const now = (Date.now() - t0) / 1000
        if (target > now) await sleep((target - now) * 1000)
      },
    }
    try { await fn(S) } catch (e) { console.log('SCENE ERR', id, e.message.split('\n')[0]) }
    const used = (Date.now() - t0) / 1000 - start
    if (used > dur) console.log('OVERRUN', id, (used - dur).toFixed(2))
    await S.wait(dur)
    offs[id] = { start: +start.toFixed(3), dur }
    console.log('done', id, start.toFixed(1))
  }
  return offs
}

let browser
async function newRec(name) {
  const ctx = await browser.newContext({
    viewport: { width: 1280, height: 720 },
    recordVideo: { dir: path.join(OUT, name), size: { width: 1280, height: 720 } },
  })
  await ctx.addInitScript(INIT)
  const page = await ctx.newPage()
  return { ctx, page, t0: Date.now() }
}
async function finish(rec) {
  const p = rec.page
  await rec.ctx.close()
  return await p.video().path()
}

;(async () => {
  browser = await chromium.launch({ channel: 'msedge', args: ['--hide-scrollbars'] })
  const result = {}

  if (!ONLY) // ============ Part A: 운영 사이트 (일반 사용자 → 테스트 관리자) ============
  {
    const rec = await newRec('A')
    const page = rec.page
    await page.goto(PROD + '/', { waitUntil: 'networkidle' })
    await sleep(1500)
    cur = { x: 900, y: 600 }
    const deck = page.locator('[aria-label^="오늘의 공고 카드"]')
    const nav = (name) => page.locator('header nav').getByText(name, { exact: true })
    const menuBtn = page.locator('header button[aria-haspopup="menu"]')

    const offs = await runScenes(rec.t0, [
      ['d01', 15, async (S) => {
        await moveTo(page, deck, 900)
        await S.wait(2.5); await hl(page, deck, 2200, 8)
      }],
      ['d02', 35, async (S) => {
        const c = await center(deck)
        await glide(page, c.x, c.y, 800)
        await sleep(600)
        await page.mouse.down(); await sleep(150)
        await glide(page, c.x + 300, c.y - 10, 900)
        await sleep(500)
        await page.mouse.up()
        await S.wait(5)
        await click(page, page.getByRole('button', { name: '패스' }))
        await S.wait(8)
        await click(page, page.getByRole('button', { name: '되돌리기' }))
        await S.wait(11)
        await deck.focus()
        await page.keyboard.press('ArrowRight'); await S.wait(13)
        await page.keyboard.press('ArrowRight'); await S.wait(15)
        await click(page, page.getByRole('button', { name: 'Pick' }))
        await S.wait(19)
        await click(page, page.getByRole('button', { name: 'Pick' }))
        await S.wait(22)
        const ring = page.getByText('역량 커버리지').first()
        await moveTo(page, ring, 800); await hl(page, ring, 2600, 28)
      }],
      ['d03', 15, async (S) => {
        await click(page, page.locator('header').getByRole('link', { name: /로그인/ }), 400)
        await page.waitForURL('**/login'); await S.wait(2.5)
        await moveTo(page, page.getByRole('button', { name: /샘플 데이터로 바로 체험/ }), 600); await S.wait(4)
        await moveTo(page, page.locator('#email'), 600); await S.wait(5.5)
        await moveTo(page, page.getByRole('button', { name: 'Google' }), 600); await S.wait(7)
        await moveTo(page, page.getByRole('button', { name: /테스트 관리자 로그인/ }), 600); await S.wait(9)
        await click(page, page.getByRole('button', { name: /샘플 데이터로 바로 체험/ }), 500)
      }],
      ['d04', 35, async (S) => {
        await click(page, nav('공고 매칭'), 400)
        await S.wait(3)
        await click(page, page.getByRole('button', { name: '서울', exact: true }), 500); await S.wait(7)
        await click(page, page.getByRole('button', { name: '마감임박순' }), 500); await S.wait(11)
        await click(page, page.getByRole('button', { name: '적합도순' }), 500); await S.wait(15)
        await click(page, page.locator('article').first(), 500); await S.wait(20)
        const radar = page.locator('main svg:has(polygon)').first()
        await moveTo(page, radar, 900); await hl(page, radar, 3000, 14)
      }],
      ['d05', 35, async (S) => {
        await click(page, nav('갭 로드맵'), 400)
        await S.wait(3.5)
        await moveTo(page, page.getByText('시장이 원하는 역량').first(), 800); await S.wait(8)
        await moveTo(page, page.getByText('SQL').first(), 800); await S.wait(13)
        const done = page.getByRole('button', { name: /완료 → 점수 반영/ }).first()
        await click(page, done, 600); await S.wait(20)
        const pt = page.getByText(/점 남음/).first()
        await moveTo(page, pt, 800); await hl(page, pt, 3000, 40)
      }],
      ['d06', 30, async (S) => {
        await click(page, nav('리라이팅'), 400)
        await S.wait(3.5)
        await click(page, page.locator('main button.h-11').nth(1), 600); await S.wait(8)
        await click(page, page.getByRole('button', { name: /수락 → 적합도 반영/ }), 700); await S.wait(15)
        await click(page, page.getByRole('button', { name: '되돌리기' }), 700)
      }],
      ['d07', 25, async (S) => {
        await click(page, nav('모의면접'), 400)
        await S.wait(3)
        await click(page, page.getByText('현업 팀장').first(), 600); await S.wait(7)
        await click(page, page.locator('textarea'), 400)
        await page.keyboard.type('공공데이터 5건을 SQL로 정제해 분석했고, 팀원과 합의해 결과를 공유했습니다.', { delay: 28 })
        await S.wait(18)
        await click(page, page.getByRole('button', { name: '제출' }), 600)
      }],
      ['d08', 10, async (S) => {
        await click(page, menuBtn, 400); await S.wait(2.5)
        await click(page, page.getByRole('menuitem', { name: /내 여정/ }), 500); await S.wait(5)
        const ring = page.locator('main svg circle').first()
        await moveTo(page, ring, 700)
      }],
      ['d09', 10, async (S) => {
        await page.goto(PROD + '/admin', { waitUntil: 'networkidle' })
        cur = { x: 640, y: 520 }
        await S.wait(2)
        const t = page.getByText('관리자 권한이 필요합니다')
        await moveTo(page, t, 700); await hl(page, t, 3000, 20)
      }],
      ['d10', 15, async (S) => {
        await click(page, menuBtn, 400); await S.wait(2)
        await click(page, page.getByRole('menuitem', { name: '로그아웃' }), 400); await S.wait(4)
        await click(page, page.locator('header').getByRole('link', { name: /로그인/ }), 400)
        await page.waitForURL('**/login'); await S.wait(8)
        await click(page, page.getByRole('button', { name: /테스트 관리자 로그인/ }), 500)
        await page.waitForURL('**/admin', { timeout: 60000 })
      }],
      ['d11', 20, async (S) => {
        await page.waitForSelector('text=서버에서 데이터를 불러오는 중', { state: 'detached', timeout: 60000 }).catch(() => {})
        await S.wait(2)
        await hl(page, page.locator('.caution'), 2400, 3)
        const cards = page.locator('main .num')
        await moveTo(page, cards.nth(0), 700); await S.wait(7)
        await moveTo(page, cards.nth(1), 700); await S.wait(10)
        await moveTo(page, cards.nth(2), 700); await S.wait(13)
        await moveTo(page, page.getByText('일별 수집 건수').first(), 800)
      }],
      ['d12', 25, async (S) => {
        await click(page, page.getByRole('button', { name: '공고 관리' }), 500)
        await S.wait(3)
        await page.mouse.wheel(0, 260); await S.wait(6)
        const reg = page.getByRole('button', { name: '공고 등록' })
        await moveTo(page, reg, 900); await hl(page, reg, 3000, 8); await S.wait(13)
        const del = page.getByRole('button', { name: '삭제' }).first()
        await moveTo(page, del, 900); await hl(page, del, 3000, 8)
      }],
      ['d13', 15, async (S) => {
        await click(page, page.getByRole('button', { name: '수집 관리' }), 500)
        await S.wait(3)
        await hl(page, page.getByText('나라일터 · 서울').first(), 2500, 10)
        const run = page.getByRole('button', { name: '수집 실행' })
        await moveTo(page, run, 900); await S.wait(8); await hl(page, run, 2500, 8)
      }],
    ])
    result.A = { video: await finish(rec), scenes: offs }
  }

  if (!ONLY) // ============ Part B: 로컬 환경 (실제 관리자, 가짜 계정) ============
  {
    const rec = await newRec('B')
    const page = rec.page
    await page.goto(LOCAL + '/login', { waitUntil: 'networkidle' })
    await sleep(1200)
    cur = { x: 900, y: 500 }
    const offs = await runScenes(rec.t0, [
      ['d14', 25, async (S) => {
        await click(page, page.locator('#email'), 400)
        await page.keyboard.type(process.env.LOCAL_ADMIN_EMAIL, { delay: 45 })
        await click(page, page.locator('#pw'), 300)
        await page.keyboard.type(process.env.LOCAL_ADMIN_PASSWORD, { delay: 45 })
        await click(page, page.getByRole('button', { name: /이메일로 로그인/ }), 500)
        await page.waitForURL('**/admin', { timeout: 30000 })
        await page.waitForSelector('text=서버에서 데이터를 불러오는 중', { state: 'detached', timeout: 30000 }).catch(() => {})
        await S.wait(8)
        await click(page, page.getByRole('button', { name: '회원 관리' }), 500)
        await S.wait(11)
        const sel = page.locator('tr', { hasText: 'user01@example.com' }).locator('select')
        await moveTo(page, sel, 800); await S.wait(14)
        await sel.selectOption('TEST_ADMIN')
        await S.wait(16)
        const msg = page.getByText('권한을 변경했습니다.').first()
        await moveTo(page, msg, 700); await hl(page, msg, 3500, 10)
      }],
    ])
    result.B = { video: await finish(rec), scenes: offs }
  }

  if (!ONLY) // ============ Part C: API 문서 ============
  {
    const rec = await newRec('C')
    const page = rec.page
    await page.goto(API + '/docs', { waitUntil: 'networkidle' })
    await page.waitForSelector('.swagger-ui .opblock', { timeout: 60000 })
    await sleep(1200)
    cur = { x: 900, y: 500 }
    const offs = await runScenes(rec.t0, [
      ['d15', 15, async (S) => {
        await glide(page, 700, 420, 600)
        for (let i = 1; i <= 4; i++) { await page.mouse.wheel(0, 260); await S.wait(i * 3) }
      }],
    ])
    result.C = { video: await finish(rec), scenes: offs }
  }

  if (!ONLY) // ============ Part D: GitHub Actions ============
  {
    const rec = await newRec('D')
    const page = rec.page
    await page.goto('https://github.com/fsclass-n/jobpick/actions', { waitUntil: 'domcontentloaded' })
    await page.waitForSelector('text=workflow runs', { timeout: 30000 }).catch(() => {})
    await sleep(1500)
    cur = { x: 900, y: 500 }
    const offs = await runScenes(rec.t0, [
      ['d16', 15, async (S) => {
        await glide(page, 760, 430, 700)
        await S.wait(3); await page.mouse.wheel(0, 220); await S.wait(7); await page.mouse.wheel(0, 200)
      }],
    ])
    result.D = { video: await finish(rec), scenes: offs }
  }

  if (ONLY === 'E') {
    const rec = await newRec('E')
    const page = rec.page
    await page.goto(PROD + '/login', { waitUntil: 'networkidle' })
    await sleep(800)
    await page.getByRole('button', { name: /테스트 관리자 로그인/ }).click()
    await page.waitForURL('**/admin', { timeout: 60000 })
    await page.waitForSelector('text=서버에서 데이터를 불러오는 중', { state: 'detached', timeout: 60000 }).catch(() => {})
    await page.getByRole('button', { name: '수집 관리' }).click()
    await sleep(1200)
    cur = { x: 640, y: 420 }
    const offs = await runScenes(rec.t0, [
      ['d13', 15, async (S) => {
        await S.wait(2)
        await hl(page, page.getByText('나라일터 · 서울').first(), 2500, 10)
        const run = page.getByRole('button', { name: '수집 실행' })
        await moveTo(page, run, 900); await S.wait(8); await hl(page, run, 2500, 8)
      }],
    ])
    result.E = { video: await finish(rec), scenes: offs }
    fs.writeFileSync(path.join(OUT, 'offsets_E.json'), JSON.stringify(result, null, 2))
    console.log('E DONE'); await browser.close(); return
  }
  fs.writeFileSync(path.join(OUT, 'offsets.json'), JSON.stringify(result, null, 2))
  console.log('ALL DONE')
  await browser.close()
})().catch((e) => { console.error('FATAL', e); process.exit(1) })
