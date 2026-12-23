#!/usr/bin/env node
/* Render 2x2 (4 slides per 1920x1080 PNG) contact sheets using the deck's ?preview=N mode. */
'use strict';

const args = process.argv.slice(2);
if (args.includes('--help') || args.includes('-h')) {
  console.log([
    'Usage: node contact_sheet.js --deck <deck-dir> [--out <dir>] [--theme <name>] [--slides 1,2,3,4]',
    '',
    'Options:',
    '  --deck <dir>       Deck directory containing index.html (default: .)',
    '  --out <dir>        Output folder for sheet-*.png (default: <deck>/.qa/contact)',
    '  --theme <name>     Optional theme override (e.g. tokyo-night, blueprint, swiss-grid)',
    '  --slides <list>    Comma-separated 1-based slide numbers (default: all slides)',
    '  --help, -h         Show this help message and exit 0'
  ].join('\n'));
  process.exit(0);
}

const { spawn } = require('child_process');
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
    try { return require(c); } catch (_) {}
  }
  throw new Error('Could not resolve playwright-core or playwright. Install playwright-core or set PLAYWRIGHT_MODULE_PATH.');
}

function findChrome() {
  for (const b of [process.env.CHROME_BIN, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].filter(Boolean)) {
    if (fs.existsSync(b)) return b;
  }
  return undefined;
}

const DECK = path.resolve(argVal('--deck', '.'));
const OUT = path.resolve(argVal('--out', path.join(DECK, '.qa', 'contact')));
const theme = argVal('--theme', '');
const onlyArg = argVal('--slides', '');

fs.mkdirSync(OUT, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
function freePort() {
  return new Promise((res, rej) => {
    const t = left => {
      if (!left) return rej(new Error('no free port'));
      const p = 41000 + Math.floor(Math.random() * 8000);
      const s = net.createServer();
      s.once('error', () => t(left - 1));
      s.listen(p, '127.0.0.1', () => s.close(() => res(p)));
    };
    t(60);
  });
}

(async () => {
  const { chromium } = loadPlaywright();
  const chromeBin = findChrome();
  const htmlText = fs.readFileSync(path.join(DECK, 'index.html'), 'utf8');
  const total = (htmlText.match(/<section class="slide\b/g) || []).length;
  const list = onlyArg ? onlyArg.split(',').map(Number).filter(Boolean) : Array.from({ length: total }, (_, i) => i + 1);

  const port = await freePort();
  const srv = spawn('python3', ['-B', '-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: DECK, stdio: 'ignore' });
  const base = 'http://127.0.0.1:' + port;
  let browser;
  try {
    for (let i = 0; i < 40; i++) {
      try { if ((await fetch(base + '/index.html')).ok) break; } catch (_) {}
      await sleep(120);
    }
    const opts = { headless: true, args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage'] };
    if (chromeBin) opts.executablePath = chromeBin;
    browser = await chromium.launch(opts);
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
    for (let k = 0; k < list.length; k += 4) {
      const group = list.slice(k, k + 4);
      const html = '<!doctype html><html><body style="margin:0;background:#0f172a;display:grid;grid-template-columns:960px 960px;grid-template-rows:540px 540px;gap:0">' +
        group.map(n => '<iframe src="' + base + '/index.html?preview=' + n + '" style="width:960px;height:540px;border:0;outline:1px solid #334155"></iframe>').join('') +
        '</body></html>';
      await page.setContent(html, { waitUntil: 'load' });
      await sleep(750);
      if (theme) {
        for (const f of page.frames().slice(1)) {
          await f.evaluate(t => {
            const l = document.getElementById('theme-link');
            if (l) l.href = 'assets/themes/' + t + '.css';
            document.documentElement.setAttribute('data-theme', t);
          }, theme).catch(() => {});
        }
        await sleep(450);
      }
      const name = path.join(OUT, (theme ? theme + '-' : '') + 'sheet-' + group.map(n => String(n).padStart(2, '0')).join('-') + '.png');
      await page.screenshot({ path: name });
      console.log(name);
    }
  } finally {
    if (browser) await browser.close().catch(() => {});
    try { process.kill(srv.pid, 'SIGTERM'); } catch (_) {}
  }
})().catch(e => { console.error(e); process.exit(1); });
