#!/usr/bin/env node
/* Gate 3 -- Headless Chrome QA for deckwright.
 * - Spins up an isolated python3 http.server on a random free port (41000-48999)
 *   and terminates ONLY that child PID on exit;
 * - Checks BOTH 1440x900 and 1920x1080 across ALL slides:
 *   console/page errors, broken/external requests, duplicate IDs, slide scroll, out-of-content-box,
 *   clipped elements, child overflow, text-outside-box, svg-text-outside-svg, svg-text-outside-its-box,
 *   footer-source-truncated;
 * - Auto-discovers and exercises EVERY interactive widget on every slide:
 *   [data-widget="matrix"] (lenses, core/full views, row click -> inspector),
 *   [data-widget="select"] (tabs, FAQ buttons, SVG g.am-node clicks),
 *   [data-widget="cf"] (counterfactual switches OFF/ON),
 *   [data-widget="stepper"] (next/dot step navigation),
 *   [data-pview] (Pareto view switcher),
 *   plus T (5-theme cycle), N (notes drawer contrast >= 4.5:1), O (overview thumbnails),
 *   and S (Presenter popup + remote .act-cue click sync). */
'use strict';

const args = process.argv.slice(2);
if (args.includes('--help') || args.includes('-h')) {
  console.log([
    'Usage: node browser_qa.js --deck <deck-dir> [--out <report-dir>] [--expect <n>] [--screenshots]',
    '',
    'Options:',
    '  --deck <dir>       Deck directory containing index.html (default: .)',
    '  --out <dir>        Directory for qa-report.json and screenshots (default: <deck>/.qa)',
    '  --expect <n>       Expected slide count (default: deck.config.json expected_slides or actual)',
    '  --screenshots      Capture 1920x1080 PNG screenshots of every slide',
    '  --help, -h         Show this help message and exit 0'
  ].join('\n'));
  process.exit(0);
}

const { spawn, execFileSync } = require('child_process');
const fs = require('fs');
const net = require('net');
const path = require('path');

function argVal(flag, def) {
  const i = args.indexOf(flag);
  return i >= 0 && i + 1 < args.length ? args[i + 1] : def;
}

function loadPlaywright() {
  const candidates = [
    process.env.PLAYWRIGHT_MODULE_PATH,
    'playwright-core',
    'playwright'
  ].filter(Boolean);
  for (const c of candidates) {
    try { return require(c); } catch (_) { /* try next */ }
  }
  throw new Error('Could not resolve playwright-core or playwright. Install playwright-core or set PLAYWRIGHT_MODULE_PATH.');
}

function findChrome() {
  const bins = [process.env.CHROME_BIN, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].filter(Boolean);
  for (const b of bins) {
    if (fs.existsSync(b)) return b;
  }
  return undefined;
}

const DECK = path.resolve(argVal('--deck', '.'));
const OUT = path.resolve(argVal('--out', path.join(DECK, '.qa')));
const SHOTS = path.join(OUT, 'screenshots');
const TAKE_SHOTS = args.includes('--screenshots');

let cfg = {};
try {
  const cp = path.join(DECK, 'deck.config.json');
  if (fs.existsSync(cp)) cfg = JSON.parse(fs.readFileSync(cp, 'utf8'));
} catch (_) {}
const EXPECT_ARG = argVal('--expect', null);
const EXPECTED = EXPECT_ARG ? parseInt(EXPECT_ARG, 10) : (cfg.expected_slides || null);

fs.mkdirSync(OUT, { recursive: true });
if (TAKE_SHOTS) fs.mkdirSync(SHOTS, { recursive: true });

const sleep = ms => new Promise(r => setTimeout(r, ms));
function freePort() {
  return new Promise((resolve, reject) => {
    const tryOne = left => {
      if (!left) return reject(new Error('no free port in 41000..48999'));
      const p = 41000 + Math.floor(Math.random() * 8000);
      const s = net.createServer();
      s.once('error', () => tryOne(left - 1));
      s.listen(p, '127.0.0.1', () => s.close(() => resolve(p)));
    };
    tryOne(60);
  });
}

async function waitHttp(url, ms) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    try { const r = await fetch(url); if (r.ok) return true; } catch (_) {}
    await sleep(120);
  }
  return false;
}

const PROBE = `
window.__qa = {
  active() { const s = [...document.querySelectorAll('.deck > .slide')]; return s.findIndex(x => x.classList.contains('is-active')) + 1; },
  stable() {
    const a = document.querySelector('.deck > .slide.is-active'); if (!a) return false;
    const st = getComputedStyle(a); const t = st.transform;
    return st.opacity === '1' && (t === 'none' || t === 'matrix(1, 0, 0, 1, 0, 0)');
  },
  describe(el) {
    if (!el || !el.tagName) return String(el);
    let d = el.tagName.toLowerCase();
    if (el.classList && el.classList.length) d += '.' + [...el.classList].slice(0, 3).join('.');
    for (const a of ['data-key', 'data-panel', 'data-results', 'data-step', 'data-variant', 'data-tool'])
      if (el.getAttribute && el.getAttribute(a)) d += '[' + a + '=' + el.getAttribute(a) + ']';
    const txt = (el.textContent || '').trim().replace(/\\s+/g, ' ').slice(0, 50);
    return d + (txt ? ' "' + txt + '"' : '');
  },
  measure(label) {
    const slide = document.querySelector('.deck > .slide.is-active');
    const out = [];
    if (!slide) return [{ state: label, kind: 'no-active-slide' }];
    const sr = slide.getBoundingClientRect();
    const scale = sr.width / slide.offsetWidth;
    const cs = getComputedStyle(slide);
    const W = slide.offsetWidth, H = slide.offsetHeight;
    const box = { l: parseFloat(cs.paddingLeft), t: parseFloat(cs.paddingTop), r: W - parseFloat(cs.paddingRight), b: H - parseFloat(cs.paddingBottom) };
    const SC = '.tscroll, .insp-body, .code, .mx-scroll';
    const TOL = 1.5;
    const rel = r => ({ x0: (r.left - sr.left) / scale, y0: (r.top - sr.top) / scale, x1: (r.right - sr.left) / scale, y1: (r.bottom - sr.top) / scale });
    const skip = el => el.closest('aside.notes, .notes, .viz-tip, defs, marker, title, .s-foot') || (el.parentElement && el.parentElement.closest(SC) && slide.contains(el.parentElement.closest(SC)));
    if (slide.scrollHeight > slide.clientHeight + 1 || slide.scrollWidth > slide.clientWidth + 1)
      out.push({ kind: 'slide-scroll', sh: slide.scrollHeight, ch: slide.clientHeight, sw: slide.scrollWidth, cw: slide.clientWidth });
    for (const el of slide.querySelectorAll('*')) {
      if (skip(el)) continue;
      const st = getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden' || el.closest('[hidden]')) continue;
      const r = el.getBoundingClientRect();
      if (r.width === 0 && r.height === 0) continue;
      const q = rel(r);
      const over = Math.max(box.l - q.x0, box.t - q.y0, q.x1 - box.r, q.y1 - box.b);
      if (over > TOL) out.push({ kind: 'out-of-content-box', el: __qa.describe(el), px: Math.round(over * 10) / 10 });
      if (!(el instanceof SVGElement)) {
        if (!el.matches(SC) && (st.overflowX !== 'visible' || st.overflowY !== 'visible') && el.tagName !== 'svg') {
          if (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1)
            out.push({ kind: 'clipped', el: __qa.describe(el), sw: el.scrollWidth, cw: el.clientWidth, sh: el.scrollHeight, ch: el.clientHeight });
        }
        if (/^(block|flex|grid|table-cell|list-item|inline-block|inline-flex|inline-grid|flow-root)$/.test(st.display) && !el.matches(SC)) {
          const pr = rel(r);
          for (const c of el.children) {
            if (skip(c)) continue;
            const cst = getComputedStyle(c);
            if (cst.display === 'none' || cst.position === 'absolute' || cst.position === 'fixed' || c.hasAttribute('hidden')) continue;
            const cr = c.getBoundingClientRect(); if (cr.width === 0 && cr.height === 0) continue;
            const cq = rel(cr);
            const o = cst.display === 'inline' ? Math.max(pr.x0 - cq.x0, cq.x1 - pr.x1) : Math.max(pr.x0 - cq.x0, pr.y0 - cq.y0, cq.x1 - pr.x1, cq.y1 - pr.y1);
            if (o > TOL) out.push({ kind: 'child-overflow', parent: __qa.describe(el), el: __qa.describe(c), px: Math.round(o * 10) / 10 });
          }
        }
      }
    }
    const tw = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = tw.nextNode())) {
      if (!n.textContent.trim()) continue;
      const pe = n.parentElement; if (!pe || skip(pe) || pe.closest('[hidden]') || pe instanceof SVGElement) continue;
      const pst = getComputedStyle(pe); if (pst.display === 'none' || pst.visibility === 'hidden') continue;
      const rg = document.createRange(); rg.selectNodeContents(n);
      for (const r of rg.getClientRects()) {
        if (r.width === 0) continue;
        const q = rel(r);
        const over = Math.max(box.l - q.x0, box.t - q.y0, q.x1 - box.r, q.y1 - box.b);
        if (over > TOL) { out.push({ kind: 'text-outside-box', el: __qa.describe(pe), text: n.textContent.trim().slice(0, 40), px: Math.round(over * 10) / 10 }); break; }
      }
    }
    for (const svg of slide.querySelectorAll('svg')) {
      if (skip(svg) || svg.closest('[hidden]')) continue;
      const s = svg.getBoundingClientRect(); if (!s.width) continue;
      for (const t of svg.querySelectorAll('text')) {
        if (t.closest('defs, marker, title')) continue;
        const tr = t.getBoundingClientRect(); if (!tr.width) continue;
        const o = Math.max(s.left - tr.left, s.top - tr.top, tr.right - s.right, tr.bottom - s.bottom) / scale;
        if (o > TOL) out.push({ kind: 'svg-text-outside-svg', el: __qa.describe(t), svg: __qa.describe(svg).slice(0, 60), px: Math.round(o * 10) / 10 });
        const cx = (tr.left + tr.right) / 2, cy = (tr.top + tr.bottom) / 2;
        let best = null, area = Infinity;
        for (const rc of t.parentNode.querySelectorAll(':scope > rect')) {
          const rr = rc.getBoundingClientRect();
          if (cx >= rr.left && cx <= rr.right && cy >= rr.top && cy <= rr.bottom && rr.width * rr.height < area) { best = rr; area = rr.width * rr.height; }
        }
        if (best) {
          const ob = Math.max(best.left - tr.left, best.top - tr.top, tr.right - best.right, tr.bottom - best.bottom) / scale;
          if (ob > 2) out.push({ kind: 'svg-text-outside-its-box', el: __qa.describe(t), px: Math.round(ob * 10) / 10 });
        }
      }
    }
    const src = slide.querySelector('.s-foot .s-src');
    if (src && src.scrollWidth > src.clientWidth + 1) out.push({ kind: 'footer-source-truncated', sw: src.scrollWidth, cw: src.clientWidth });
    return out.map(o => Object.assign({ state: label }, o));
  },
  dupIds() { const m = {}; document.querySelectorAll('[id]').forEach(e => { m[e.id] = (m[e.id] || 0) + 1; }); return Object.keys(m).filter(k => m[k] > 1); },
  slide(n) { return document.querySelectorAll('.deck > .slide')[n - 1]; },
  visiblePanels(n, sel) { const s = __qa.slide(n); return [...s.querySelectorAll(sel)].filter(p => !p.hasAttribute('hidden') && getComputedStyle(p).display !== 'none').map(p => p.getAttribute('data-panel') || p.getAttribute('data-variant') || p.getAttribute('data-step')); }
};`;

async function main() {
  const { chromium } = loadPlaywright();
  const chromeBin = findChrome();
  const port = await freePort();
  const server = spawn('python3', ['-B', '-m', 'http.server', String(port), '--bind', '127.0.0.1'], {
    cwd: DECK,
    stdio: ['ignore', 'ignore', 'pipe']
  });
  const base = 'http://127.0.0.1:' + port;
  const report = {
    generated_at: new Date().toISOString(),
    deck_dir: DECK,
    server: { port, pid: server.pid },
    chrome: chromeBin ? execFileSync(chromeBin, ['--version']).toString().trim() : 'playwright-bundled',
    viewports: {},
    interactions: [],
    screenshots: [],
    totals: {},
    pass: false
  };

  let browser;
  let actualTotal = EXPECTED || 0;
  try {
    if (!(await waitHttp(base + '/index.html', 8000))) throw new Error('http.server did not start on ' + port);
    const launchOpts = {
      headless: true,
      args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--no-first-run', '--no-default-browser-check', '--disable-extensions']
    };
    if (chromeBin) launchOpts.executablePath = chromeBin;
    browser = await chromium.launch(launchOpts);

    for (const [W, H] of [[1440, 900], [1920, 1080]]) {
      const vpKey = W + 'x' + H;
      const V = { console_errors: [], page_errors: [], broken_requests: [], external_requests: [], requests: 0, overflow: [], slides_checked: 0, duplicate_ids: [], interactions: [] };
      report.viewports[vpKey] = V;
      const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
      await ctx.addInitScript(PROBE);
      const attach = (pg, tag) => {
        pg.on('console', m => { if (m.type() === 'error') V.console_errors.push({ where: tag, text: m.text(), loc: m.location() }); });
        pg.on('pageerror', e => V.page_errors.push({ where: tag, text: String((e && e.message) || e) }));
        pg.on('request', rq => {
          V.requests++;
          const u = rq.url();
          if (!(u.startsWith(base + '/') || u.startsWith('data:') || u.startsWith('about:') || u.startsWith('blob:')))
            V.external_requests.push({ where: tag, url: u });
        });
        pg.on('requestfailed', rq => V.broken_requests.push({ where: tag, url: rq.url(), why: rq.failure() && rq.failure().errorText }));
        pg.on('response', rs => { if (rs.status() >= 400) V.broken_requests.push({ where: tag, url: rs.url(), status: rs.status() }); });
      };
      ctx.on('page', pg => attach(pg, 'popup'));
      const page = await ctx.newPage();
      attach(page, 'main');

      const ok = (name, pass, detail) => { const r = { viewport: vpKey, name, pass: !!pass, detail }; V.interactions.push(r); report.interactions.push(r); return pass; };
      const stable = async () => { await page.waitForFunction(() => window.__qa.stable(), null, { timeout: 4000 }).catch(() => {}); await sleep(60); };
      const goto = async n => { await page.evaluate(k => { location.hash = '#/' + k; }, n); await page.waitForFunction(k => window.__qa.active() === k, n, { timeout: 4000 }); await stable(); };
      const measure = async label => {
        const cur = await page.evaluate(() => window.__qa.active());
        const m = await page.evaluate(l => window.__qa.measure(l), label);
        m.forEach(x => V.overflow.push(Object.assign({ slide: cur }, x)));
        return m;
      };
      const clickIn = async (n, sel) => { await page.locator('.deck > .slide:nth-of-type(' + n + ') ' + sel).first().click(); await sleep(100); };

      await page.goto(base + '/index.html#/1', { waitUntil: 'load' });
      await page.waitForFunction(() => document.querySelector('.deck > .slide.is-active'), null, { timeout: 8000 });
      await page.evaluate(() => document.fonts && document.fonts.ready);
      await stable();
      V.duplicate_ids = await page.evaluate(() => window.__qa.dupIds());

      const nSlides = await page.evaluate(() => document.querySelectorAll('.deck > .slide').length);
      actualTotal = EXPECTED || nSlides;
      ok('slide count matches expected', nSlides === actualTotal && nSlides > 0, { nSlides, expected: actualTotal });

      let walkOk = true;
      for (let n = 1; n <= nSlides; n++) {
        if (n > 1) {
          await page.keyboard.press('ArrowRight');
          await page.waitForFunction(k => window.__qa.active() === k, n, { timeout: 4000 }).catch(() => { walkOk = false; });
          await stable();
        }
        await measure('default');
        V.slides_checked++;
        if (TAKE_SHOTS && W === 1920) {
          const f = path.join(SHOTS, 's' + String(n).padStart(2, '0') + '.png');
          await page.screenshot({ path: f });
          report.screenshots.push(f);
        }
      }
      ok('keyboard ArrowRight walks 1..' + nSlides, walkOk && (await page.evaluate(() => window.__qa.active())) === nSlides, nSlides);
      if (nSlides >= 2) {
        await page.keyboard.press('ArrowLeft');
        await stable();
        ok('keyboard ArrowLeft goes back', (await page.evaluate(() => window.__qa.active())) === nSlides - 1, null);
      }

      const widgetMap = await page.evaluate(() => {
        const slides = [...document.querySelectorAll('.deck > .slide')];
        return slides.map((s, idx) => {
          const n = idx + 1;
          return {
            n,
            hasMatrix: !!s.querySelector('[data-widget="matrix"]'),
            lenses: [...s.querySelectorAll('[data-widget="matrix"] button[data-lens]')].map(b => b.getAttribute('data-lens')),
            hasFullView: !!s.querySelector('[data-widget="matrix"] button[data-view="full"]'),
            selectKeys: s.querySelector('[data-widget="select"]') ? [...new Set([...s.querySelectorAll('[data-widget="select"] [data-key]')].map(el => el.getAttribute('data-key')))] : [],
            cfKeys: [...s.querySelectorAll('[data-widget="cf"] button.sw[data-cf]')].map(b => b.getAttribute('data-cf')),
            stepperDots: s.querySelectorAll('[data-widget="stepper"] .stp-dot[data-step]').length,
            pviews: [...s.querySelectorAll('button[data-pview]')].map(b => b.getAttribute('data-pview')),
            actCues: [...s.querySelectorAll('aside.notes .act-cue[data-act]')].map(b => b.getAttribute('data-act'))
          };
        });
      });

      let remoteTestTarget = null;

      for (const wm of widgetMap) {
        if (wm.hasMatrix) {
          await goto(wm.n);
          for (const L of wm.lenses) {
            await clickIn(wm.n, 'button[data-lens="' + L + '"]');
            const chk = await page.evaluate(k => {
              const s = window.__qa.slide(k);
              const rows = s.querySelectorAll('tr.row').length;
              let span = 0; s.querySelectorAll('td.cls').forEach(td => { span += +(td.getAttribute('rowspan') || 1); });
              return { rows, span };
            }, wm.n);
            ok(`S${wm.n} matrix lens ${L} rowspan==rows`, chk.rows > 0 && chk.rows === chk.span, chk);
            await measure(`S${wm.n} lens ${L}`);
          }
          if (wm.hasFullView) {
            await clickIn(wm.n, 'button[data-view="full"]');
            await measure(`S${wm.n} matrix full`);
            await clickIn(wm.n, 'button[data-view="core"]');
          }
        }

        if (wm.selectKeys.length > 0) {
          await goto(wm.n);
          let selOk = true;
          for (const key of wm.selectKeys) {
            await clickIn(wm.n, '[data-widget="select"] [data-key="' + key + '"]');
            const vis = await page.evaluate(k => window.__qa.visiblePanels(k, '[data-panel]'), wm.n);
            if (!(vis.length >= 1 && vis.every(v => v === key))) selOk = false;
            await measure(`S${wm.n} select ${key}`);
          }
          ok(`S${wm.n} select keys (${wm.selectKeys.length})`, selOk, wm.selectKeys);
          if (!remoteTestTarget && wm.actCues.some(a => a.startsWith('select:')) && wm.selectKeys.length >= 2) {
            remoteTestTarget = { slide: wm.n, act: 'select:' + wm.selectKeys[wm.selectKeys.length - 1], key: wm.selectKeys[wm.selectKeys.length - 1] };
          }
        }

        if (wm.cfKeys.length > 0) {
          await goto(wm.n);
          let cfOk = true;
          for (const key of wm.cfKeys) {
            await clickIn(wm.n, 'button.sw[data-cf="' + key + '"]');
            const v1 = await page.evaluate(k => window.__qa.visiblePanels(k, '[data-variant]'), wm.n);
            if (!(v1.length === 1 && v1[0] === key)) cfOk = false;
            await measure(`S${wm.n} cf ${key}`);
            await clickIn(wm.n, 'button.sw[data-cf="' + key + '"]');
            const v2 = await page.evaluate(k => window.__qa.visiblePanels(k, '[data-variant]'), wm.n);
            if (!(v2.length === 1 && v2[0] === 'all')) cfOk = false;
          }
          ok(`S${wm.n} counterfactual switches (${wm.cfKeys.length})`, cfOk, wm.cfKeys);
        }

        if (wm.stepperDots > 0) {
          await goto(wm.n);
          let stOk = true;
          for (let s = 2; s <= wm.stepperDots; s++) {
            await clickIn(wm.n, 'button.btn[data-nav="next"]');
            const st = await page.evaluate(k => {
              const sl = window.__qa.slide(k);
              return { cur: sl.querySelector('[data-widget="stepper"]').getAttribute('data-cur'), cards: window.__qa.visiblePanels(k, '.stp-card[data-step]') };
            }, wm.n);
            if (!(st.cur === String(s) && st.cards.length === 1 && st.cards[0] === String(s))) stOk = false;
            await measure(`S${wm.n} step ${s}`);
          }
          await clickIn(wm.n, '.stp-dot[data-step="1"]');
          ok(`S${wm.n} stepper (${wm.stepperDots} steps)`, stOk, wm.stepperDots);
        }

        if (wm.pviews.length > 0) {
          await goto(wm.n);
          let pvOk = true;
          for (const pv of wm.pviews) {
            await clickIn(wm.n, 'button[data-pview="' + pv + '"]');
            const hasPlots = await page.evaluate(k => window.__qa.slide(k).querySelectorAll('.pv-plot .viz svg').length > 0, wm.n);
            if (!hasPlots) pvOk = false;
            await measure(`S${wm.n} pview ${pv}`);
          }
          ok(`S${wm.n} pareto views (${wm.pviews.length})`, pvOk, wm.pviews);
        }
      }

      /* T theme cycling */
      await goto(1);
      const declaredThemes = await page.evaluate(() => (document.documentElement.getAttribute('data-themes') || '').split(',').map(s => s.trim()).filter(Boolean));
      if (declaredThemes.length > 1) {
        const seen = [];
        for (let i = 0; i < declaredThemes.length; i++) {
          await page.keyboard.press('t');
          await sleep(180);
          const th = await page.evaluate(() => document.documentElement.getAttribute('data-theme'));
          seen.push(th);
          await measure('S1 theme ' + th);
        }
        ok('T cycles all declared themes', seen.length === declaredThemes.length && seen[seen.length - 1] === declaredThemes[0], seen);
      }

      /* N notes drawer WCAG contrast >= 4.5:1 */
      await goto(1);
      await page.keyboard.press('n');
      await sleep(300);
      const nc = await page.evaluate(() => {
        const o = document.querySelector('.notes-overlay');
        const parse = c => {
          const m = c.match(/^rgba?\(([^)]+)\)/);
          if (m) { const v = m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat); return { r: v[0], g: v[1], b: v[2], a: v.length > 3 ? v[3] : 1 }; }
          return { r: 0, g: 0, b: 0, a: 0 };
        };
        const lum = ({ r, g, b }) => { const f = x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
        const bg = parse(getComputedStyle(o).backgroundColor), Lb = lum(bg);
        let min = 99, worst = null, n = 0;
        o.querySelectorAll('p, strong').forEach(el => {
          const cs = getComputedStyle(el).color, L = lum(parse(cs));
          const cr = (Math.max(L, Lb) + 0.05) / (Math.min(L, Lb) + 0.05); n++;
          if (cr < min) { min = cr; worst = el.tagName + ' ' + cs; }
        });
        return { open: o.classList.contains('open'), bgAlpha: bg.a, elements: n, min: +min.toFixed(2), worst };
      });
      ok('N drawer contrast >= 4.5:1', nc.open && nc.bgAlpha === 1 && nc.elements >= 2 && nc.min >= 4.5, nc);
      await page.keyboard.press('n');
      await sleep(250);

      /* O overview grid */
      await page.keyboard.press('o');
      await sleep(350);
      const ov = await page.evaluate(() => { const o = document.querySelector('.overview'); return { open: !!(o && o.classList.contains('open')), thumbs: o ? o.querySelectorAll('.thumb').length : 0 }; });
      await page.keyboard.press('Escape');
      await sleep(220);
      ok('O overview shows all thumbnails', ov.open && ov.thumbs === nSlides, ov);

      /* S Presenter window + 2-way .act-cue remote sync */
      const targetSlide = remoteTestTarget ? remoteTestTarget.slide : 1;
      await goto(targetSlide);
      const [pop] = await Promise.all([ctx.waitForEvent('page', { timeout: 6000 }), page.keyboard.press('s')]);
      await pop.waitForLoadState('load').catch(() => {});
      await pop.waitForFunction(() => document.getElementById('iframe-cur') && document.getElementById('notes-body') && document.getElementById('notes-body').textContent.trim().length > 10, null, { timeout: 8000 }).catch(() => {});
      await sleep(500);
      const pCount = await pop.evaluate(() => (document.getElementById('timer-count') || {}).textContent);
      if (remoteTestTarget) {
        const cueSel = '#notes-body .act-cue[data-act="' + remoteTestTarget.act + '"]';
        if (await pop.locator(cueSel).count() > 0) {
          await pop.locator(cueSel).first().click();
          await sleep(300);
          const syncVis = await page.evaluate(k => window.__qa.visiblePanels(k, '[data-panel]'), targetSlide);
          ok('S presenter opens and remotely switches audience widget via .act-cue',
            new RegExp('^' + targetSlide + ' \\/ ' + nSlides).test(pCount || '') && syncVis.includes(remoteTestTarget.key),
            { pCount, syncVis });
        } else {
          ok('S presenter opens at slide ' + targetSlide, new RegExp('^' + targetSlide + ' \\/ ' + nSlides).test(pCount || ''), { pCount });
        }
      } else {
        ok('S presenter opens at slide ' + targetSlide, new RegExp('^' + targetSlide + ' \\/ ' + nSlides).test(pCount || ''), { pCount });
      }
      await pop.close();

      V.duplicate_ids = V.duplicate_ids.concat(await page.evaluate(() => window.__qa.dupIds()));
      await ctx.close();
    }
  } finally {
    if (browser) await browser.close().catch(() => {});
    try { process.kill(server.pid, 'SIGTERM'); } catch (_) {}
    await sleep(250);
    let alive = true; try { process.kill(server.pid, 0); } catch (_) { alive = false; }
    report.server.killed = !alive;
  }

  const T = { console_errors: 0, page_errors: 0, broken_requests: 0, external_requests: 0, overflow: 0, duplicate_ids: 0, slides_checked: 0, interactions_failed: 0, interactions: 0 };
  for (const v of Object.values(report.viewports)) {
    T.console_errors += v.console_errors.length;
    T.page_errors += v.page_errors.length;
    T.broken_requests += v.broken_requests.length;
    T.external_requests += v.external_requests.length;
    T.overflow += v.overflow.length;
    T.duplicate_ids += v.duplicate_ids.length;
    T.slides_checked += v.slides_checked;
  }
  T.interactions = report.interactions.length;
  T.interactions_failed = report.interactions.filter(i => !i.pass).length;
  report.totals = T;
  report.pass = T.console_errors === 0 && T.page_errors === 0 && T.broken_requests === 0 &&
    T.external_requests === 0 && T.overflow === 0 && T.duplicate_ids === 0 &&
    T.interactions_failed === 0 && T.slides_checked === 2 * actualTotal && report.server.killed;

  const repPath = path.join(OUT, 'qa-report.json');
  fs.writeFileSync(repPath, JSON.stringify(report, null, 2));
  console.log(JSON.stringify({ totals: T, pass: report.pass, report: repPath, server: { port: report.server.port, killed: report.server.killed } }));
  const fails = report.interactions.filter(i => !i.pass);
  if (fails.length) console.log('FAILED INTERACTIONS:', JSON.stringify(fails, null, 2).slice(0, 3000));
  const byKind = {};
  for (const v of Object.values(report.viewports)) v.overflow.forEach(o => { const k = `S${o.slide} [${o.state}] ${o.kind} ${(o.el || '').slice(0, 70)}`; byKind[k] = (byKind[k] || 0) + 1; });
  const ks = Object.keys(byKind);
  if (ks.length) console.log('OVERFLOW:\n' + ks.slice(0, 60).map(k => '  ' + k + ' x' + byKind[k]).join('\n'));
  process.exit(report.pass ? 0 : 1);
}

main().catch(e => { console.error('QA crashed:', (e && e.stack) || e); process.exit(2); });
