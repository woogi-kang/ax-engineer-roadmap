// Runs everything deck 108 (URL에 상태 두기) shows on a real next-cafe and saves it to tools/out/res.json and tools/out/shots/.
// 1. PROJ is the next-cafe 95 made (create-next-app 16.5.1, recommended defaults, Cache Components on) with node_modules.
//    Each state copies app/, components/, data/ from tools/start (108's end) or 107's tools/start and changes a few lines:
//    s107 (the page ignores ?q=), usestate (components/MenuSearch.tsx, the useState search, put on /menu), oldq (MenuFilter's old one-line replace that
//    passes /menu? when both values are cleared), push (router.push), debounce (300 ms setTimeout), noawait, arr (q ?? ""),
//    nouseclient, noloading (app/menu/loading.tsx deleted), logsp (console.log of the awaited searchParams), link (two Links
//    on the home page).
// 2. The notice server (92's cafe-server, python3 -m http.server 8000) must be running; data/menus.json gives the menus.
// 3. Google Fonts cannot be reached from the build machine: NEXT_FONT_GOOGLE_MOCKED_RESPONSES points at a stand-in.
// Usage (chapter folder): PROJ=~/next-cafe FONTMOCK=/path/fontmock.js node tools/demo.js [dev|variants|build|errors|node ...]
// With no step names every step runs; the result is merged into tools/out/res.json.
const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const PROJ = process.env.PROJ || path.join(os.homedir(), 'next-cafe');
const PORT = process.env.PORT || '3000';
const URL0 = `http://localhost:${PORT}`;
const START = path.join(__dirname, 'start');
const S107 = path.join(__dirname, '..', '..', '107-next-http', 'tools', 'start');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const RESF = path.join(OUT, 'res.json');
const res = fs.existsSync(RESF) ? JSON.parse(fs.readFileSync(RESF, 'utf8')) : {};
res.steps = res.steps || {};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '').replace(/\r/g, '');
const ENV = { ...process.env, NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '0' };
if (process.env.FONTMOCK) ENV.NEXT_FONT_GOOGLE_MOCKED_RESPONSES = process.env.FONTMOCK;

// ---------- states ----------
function sub(text, a, b) {
  if (!text.includes(a)) throw new Error('state edit: not found: ' + a);
  return text.replace(a, b);
}
const MF = 'components/MenuFilter.tsx', PG = 'app/menu/page.tsx', HOME = 'app/page.tsx';
const FIXED = '    const query = params.toString();\n    router.replace(query ? `${pathname}?${query}` : pathname);\n';
const OLD = '    router.replace(`${pathname}?${params.toString()}`);\n';
const STATES = {
  s108: [START, {}],
  s107: [S107, {}],
  usestate: [S107, {
    [PG]: (t) => sub(sub(t, 'import MenuCard from "@/components/MenuCard";\n', 'import MenuSearch from "@/components/MenuSearch";\n'),
      /\n        \{list\.map[\s\S]*?\)\)\}\n/.exec(t)[0], '\n        <MenuSearch menus={list} />\n'),
  }],
  oldq: [START, { [MF]: (t) => sub(t, FIXED, OLD) }],
  push: [START, { [MF]: (t) => sub(t, 'router.replace(', 'router.push(') }],
  debounce: [START, {
    [MF]: (t) => sub(sub(t, '"next/navigation";\n\n', '"next/navigation";\n\nlet timer = 0;\n\n'),
      '        onChange={(e) => update("q", e.target.value)}\n',
      '        onChange={(e) => {\n          const value = e.target.value;\n          window.clearTimeout(timer);\n          timer = window.setTimeout(() => update("q", value), 300);\n        }}\n'),
  }],
  noawait: [START, { [PG]: (t) => sub(t, '= await searchParams;', '= searchParams;') }],
  arr: [START, { [PG]: (t) => sub(t, 'typeof q === "string" ? q : ""', 'q ?? ""') }],
  nouseclient: [START, { [MF]: (t) => sub(t, '"use client";\n\n', '') }],
  noloading: [START, { 'app/menu/loading.tsx': () => null }],
  logsp: [START, { [PG]: (t) => sub(t, '  const { q, sort } = await searchParams;\n', '  console.log(await searchParams);\n  const { q, sort } = await searchParams;\n') }],
  link: [START, {
    [HOME]: (t) => sub(sub(t, 'import { Jua } from "next/font/google";\n', 'import { Jua } from "next/font/google";\nimport Link from "next/link";\n'),
      '      <CallButton />\n',
      '      <Link\n        href={{ pathname: "/menu", query: { q: "모카" } }}\n        className="mt-2 inline-block text-amber-800 underline"\n      >\n        모카 보러 가기\n      </Link>\n'
      + '      <Link\n        href="/menu?sort=price-asc"\n        className="ml-4 mt-2 inline-block text-amber-800 underline"\n      >\n        싼 메뉴부터 보기\n      </Link>\n      <CallButton />\n'),
  }],
};

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

function applyState(name) {
  const [src, edits] = STATES[name];
  for (const d of ['app', 'components', 'data']) {
    fs.rmSync(path.join(PROJ, d), { recursive: true, force: true });
    fs.cpSync(path.join(src, d), path.join(PROJ, d), { recursive: true });
  }
  const files = {};
  for (const [f, fn] of Object.entries(edits)) {
    const to = path.join(PROJ, f);
    const before = fs.existsSync(to) ? fs.readFileSync(to, 'utf8') : '';
    const after = fn(before);
    if (after === null) { fs.rmSync(to); files[f] = null; continue; }
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.writeFileSync(to, after);
  }
  for (const f of [PG, MF, HOME, 'components/MenuSearch.tsx']) {
    const p = path.join(PROJ, f);
    if (fs.existsSync(p)) files[f] = fs.readFileSync(p, 'utf8');
  }
  return files;
}

// ---------- processes ----------
function npm(args) {
  const t0 = Date.now();
  const r = spawnSync('npm', args, { cwd: PROJ, env: ENV, encoding: 'utf8', timeout: 1200000 });
  return { code: r.status, out: strip((r.stdout || '') + (r.stderr || '')), ms: Date.now() - t0 };
}
function sh(cmd) {
  const r = spawnSync('bash', ['-c', cmd], { cwd: PROJ, env: ENV, encoding: 'utf8', timeout: 120000 });
  return strip((r.stdout || '') + (r.stderr || ''));
}
async function bg(args, ready = 'Ready') {
  const p = spawn('npx', args, { cwd: PROJ, detached: true, env: ENV });
  const box = { p, log: '' };
  p.stdout.on('data', (d) => { box.log += d; });
  p.stderr.on('data', (d) => { box.log += d; });
  for (let i = 0; i < 600 && !strip(box.log).includes(ready); i++) await sleep(200);
  await sleep(500);
  return box;
}
async function kill(box) { try { process.kill(-box.p.pid, 'SIGTERM'); } catch (e) {} await sleep(1500); }
const devStart = () => bg(['next', 'dev', '-p', PORT]);
const prodStart = () => bg(['next', 'start', '-p', PORT]);
async function warm(paths) { for (const u of paths) { try { await (await fetch(URL0 + u)).text(); } catch (e) {} } }
const log = (box) => strip(box.log);
const gets = (text) => text.split('\n').filter((l) => /^\s*GET \//.test(l));

function rects() {
  const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => {
    const b = n.getBoundingClientRect();
    return { text: (n.value !== undefined && n.tagName !== 'BUTTON' ? n.value : n.textContent).trim().slice(0, 40), rect: [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height] };
  });
  return { h1: pick('h1'), h2: pick('h2'), p: pick('p'), a: pick('a'), input: pick('input'), select: pick('select'), body: document.body.scrollHeight };
}
async function newPage(browser) {
  const ctx = await browser.newContext({ viewport: { width: 560, height: 900 }, deviceScaleFactor: 2, locale: 'ko-KR' });
  return [ctx, await ctx.newPage()];
}
async function snap(page, name, extra = {}) {
  await page.screenshot({ path: path.join(SHOTS, name + '.png'), fullPage: true });
  const rec = { url: page.url().replace(URL0, ''), dom: await page.evaluate(rects), ...extra };
  rec.select = await page.evaluate(() => { const s = document.querySelector('select'); return s ? s.options[s.selectedIndex].text : null; });
  res.steps[name] = rec;
  console.log('shot', name, rec.url);
  return rec;
}
async function shot(browser, name, url, wait = 2500) {
  const [ctx, page] = await newPage(browser);
  await page.goto(URL0 + url, { waitUntil: 'load', timeout: 120000 });
  await sleep(wait);
  const r = await snap(page, name);
  await ctx.close();
  return r;
}
const ANCH = `grep -o '<a href="/menu/[0-9]*">[^<]*</a>'`;
const C = {
  ra: `curl -s -G ${URL0}/menu --data-urlencode "q=라" | ${ANCH}`,
  desc: `curl -s "${URL0}/menu?sort=price-desc" | ${ANCH}`,
  bingsu: `curl -s -G ${URL0}/menu --data-urlencode "q=빙수" | grep -o '<p class="text-lg text-amber-700">[^/]*</p>'`,
  input: `curl -s -G ${URL0}/menu --data-urlencode "q=라" --data-urlencode "sort=price-asc" | grep -o '<input[^>]*>'`,
  ka: `curl -s -G ${URL0}/menu --data-urlencode "q=카" --data-urlencode "sort=price-desc" | ${ANCH}`,
  two: `curl -s -G ${URL0}/menu --data-urlencode "q=라" --data-urlencode "q=모" | ${ANCH}`,
  raw: `curl -si "${URL0}/menu?q=라" | head -3`,
  enc: `curl -si "${URL0}/menu?q=%EB%9D%BC" | head -1`,
};
function curls(keys) {
  const o = {};
  for (const k of keys) o[k] = { cmd: C[k], out: sh(C[k]) };
  return o;
}

// one input fill per value, `gap` ms apart, the way the input event fires while a word is typed
async function fills(page, values, gap) {
  const urls = [];
  for (const v of values) {
    await page.fill('input', v);
    await sleep(gap);
    urls.push(page.url().replace(URL0, ''));
  }
  return urls;
}

const STEPS = {
  async dev(browser) {
    applyState('s108');
    const d = await devStart();
    await warm(['/menu', '/menu?q=a', '/']);
    res.dev108 = { curl: curls(['ra', 'desc', 'bingsu', 'input', 'ka', 'two', 'raw', 'enc']) };
    await shot(browser, 'd_ra', '/menu?q=' + encodeURIComponent('라'));
    await shot(browser, 'd_bingsu', '/menu?q=' + encodeURIComponent('빙수'));
    await shot(browser, 'd_asc', '/menu?sort=price-asc');
    await shot(browser, 'd_ka_desc', '/menu?q=' + encodeURIComponent('카') + '&sort=price-desc');
    await shot(browser, 'd_two', '/menu?q=' + encodeURIComponent('라') + '&q=' + encodeURIComponent('모'));
    await shot(browser, 'd_newtab', '/menu?q=' + encodeURIComponent('라') + '&sort=price-asc');
    // typing: each step's URL, and the dev log lines it caused
    let [ctx, page] = await newPage(browser);
    await page.goto(URL0 + '/menu', { waitUntil: 'load' }); await sleep(2500);
    await snap(page, 'd_type0');
    let at = log(d).length;
    const rq = [];
    page.on('request', (r) => { if (r.url().includes('_rsc')) rq.push(r.url().replace(URL0, '')); });
    const typed = await fills(page, ['모', '모카'], 1500);
    await snap(page, 'd_type_moka');
    await page.selectOption('select', 'price-asc'); await sleep(1500);
    typed.push(page.url().replace(URL0, ''));
    await snap(page, 'd_type_asc');
    await page.fill('input', ''); await sleep(1500);
    typed.push(page.url().replace(URL0, ''));
    await page.selectOption('select', ''); await sleep(1500);
    typed.push(page.url().replace(URL0, ''));
    await snap(page, 'd_type_clear');
    res.dev108.typed = typed;
    await shot(browser, 'd_newtab_moka', typed[2]);
    res.dev108.typedLog = gets(log(d).slice(at));
    res.dev108.rsc = rq.slice();
    // replace and the back button: / -> nav 메뉴 -> type 모, 모카 -> back
    await page.goto(URL0 + '/', { waitUntil: 'load' }); await sleep(1500);
    await page.click('nav >> text=메뉴'); await sleep(2500);
    const seq = ['/', page.url().replace(URL0, '')];
    seq.push(...await fills(page, ['모', '모카'], 1500));
    await page.goBack(); await sleep(2500);
    res.dev108.back = { seq, after: page.url().replace(URL0, '') };
    await snap(page, 'd_replace_back');
    // the letters of a Korean word as the input event sees them (ㅇ, 아, 암, 아메), 100 ms apart
    await page.goto(URL0 + '/menu', { waitUntil: 'load' }); await sleep(2500);
    at = log(d).length;
    res.dev108.ime = { urls: await fills(page, ['ㅇ', '아', '암', '아메'], 100) };
    await sleep(2500);
    res.dev108.ime.final = page.url().replace(URL0, '');
    res.dev108.ime.log = gets(log(d).slice(at));
    await ctx.close();
    res.dev108.log = log(d);
    await kill(d);
  },

  async variants(browser) {
    const V = (res.variants = res.variants || {});
    // 107: the page does not read ?q=
    applyState('s107');
    let d = await devStart();
    await warm(['/menu']);
    V.s107 = { curl: curls(['ra']) };
    await shot(browser, 'v107_ra', '/menu?q=' + encodeURIComponent('라'));
    await kill(d);
    // 90's useState search: type 라, then reload
    V.usestate = { files: applyState('usestate') };
    d = await devStart();
    await warm(['/menu']);
    let [ctx, page] = await newPage(browser);
    await page.goto(URL0 + '/menu', { waitUntil: 'load' }); await sleep(2500);
    await page.fill('input', '라'); await sleep(1200);
    await snap(page, 'vus_typed');
    await page.reload({ waitUntil: 'load' }); await sleep(2500);
    await snap(page, 'vus_reload');
    await ctx.close();
    await kill(d);
    // the old one-line replace: clear both values
    V.oldq = { files: applyState('oldq') };
    d = await devStart();
    await warm(['/menu']);
    [ctx, page] = await newPage(browser);
    await page.goto(URL0 + '/menu', { waitUntil: 'load' }); await sleep(2500);
    let at0 = log(d).length;
    const rq = [];
    page.on('request', (r) => { if (r.url().includes('_rsc')) rq.push(r.url().replace(URL0, '')); });
    const o = [];
    await page.fill('input', '라'); await sleep(1500); o.push(page.url().replace(URL0, ''));
    await page.selectOption('select', 'price-asc'); await sleep(1500); o.push(page.url().replace(URL0, ''));
    await page.fill('input', ''); await sleep(1500); o.push(page.url().replace(URL0, ''));
    await page.selectOption('select', ''); await sleep(1500); o.push(page.url().replace(URL0, ''));
    await snap(page, 'vold_clear');
    V.oldq.urls = o;
    V.oldq.log = gets(log(d).slice(at0));
    V.oldq.rsc = rq;
    V.oldq.href = await page.evaluate(() => location.href.replace(location.origin, ''));
    await ctx.close();
    await kill(d);
    // push: the back button undoes one letter at a time
    V.push = { files: applyState('push') };
    d = await devStart();
    await warm(['/menu', '/']);
    [ctx, page] = await newPage(browser);
    await page.goto(URL0 + '/', { waitUntil: 'load' }); await sleep(1500);
    await page.click('nav >> text=메뉴'); await sleep(2500);
    const seq = ['/', page.url().replace(URL0, '')];
    seq.push(...await fills(page, ['모', '모카'], 1500));
    const back = [];
    for (let i = 0; i < 3; i++) { await page.goBack(); await sleep(2000); back.push(page.url().replace(URL0, '')); }
    V.push.back = { seq, back };
    await ctx.close();
    await kill(d);
    // debounce: the same letters, one replace
    V.debounce = { files: applyState('debounce') };
    d = await devStart();
    await warm(['/menu']);
    [ctx, page] = await newPage(browser);
    await page.goto(URL0 + '/menu', { waitUntil: 'load' }); await sleep(2500);
    let at = log(d).length;
    V.debounce.urls = await fills(page, ['ㅇ', '아', '암', '아메'], 100);
    await sleep(2500);
    V.debounce.final = page.url().replace(URL0, '');
    V.debounce.log = gets(log(d).slice(at));
    await ctx.close();
    await kill(d);
    // no await: dev draws every menu and logs an error
    V.noawait = { files: applyState('noawait') };
    d = await devStart();
    await warm(['/menu']);
    at = log(d).length;
    V.noawait.curl = curls(['ra']);
    await sleep(1500);
    V.noawait.log = log(d).slice(at);
    await shot(browser, 'vnoawait_ra', '/menu?q=' + encodeURIComponent('라'));
    await kill(d);
    // what await searchParams gives for three addresses
    V.logsp = { files: applyState('logsp') };
    d = await devStart();
    await warm(['/menu?q=x']); await sleep(2000);
    V.logsp.runs = [];
    for (const u of ['/menu?q=' + encodeURIComponent('라'), '/menu?q=' + encodeURIComponent('라') + '&q=' + encodeURIComponent('모'), '/menu']) {
      at = log(d).length;
      await (await fetch(URL0 + u)).text();
      await sleep(1200);
      V.logsp.runs.push({ url: u, log: log(d).slice(at) });
    }
    await kill(d);
    // Link on the home page
    V.link = { files: applyState('link') };
    d = await devStart();
    await warm(['/', '/menu']);
    V.link.anchors = sh(`curl -s ${URL0}/ | grep -o '<a class="[^"]*underline"[^>]*>[^<]*</a>'`);
    [ctx, page] = await newPage(browser);
    await page.goto(URL0 + '/', { waitUntil: 'load' }); await sleep(2500);
    await snap(page, 'vlink_home');
    await page.click('text=모카 보러 가기'); await sleep(3000);
    await snap(page, 'vlink_moka');
    await ctx.close();
    await kill(d);
    applyState('s108');
  },

  async build(browser) {
    applyState('s107');
    fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
    res.build107 = npm(['run', 'build']);
    console.log('build107', res.build107.code);
    res.files108 = applyState('s108');
    fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
    res.build108 = npm(['run', 'build']);
    console.log('build108', res.build108.code);
    const st = await prodStart();
    await warm(['/menu']);
    const at = log(st).length;
    res.start = {
      html: await (await fetch(URL0 + '/menu?q=' + encodeURIComponent('라'))).text(),
      headers: sh(`curl -sI -G ${URL0}/menu --data-urlencode "q=라" | grep -i -E '^(HTTP|cache-control|x-nextjs-postponed)'`),
      headersHome: sh(`curl -sI ${URL0}/ | grep -i -E '^(HTTP|cache-control|x-nextjs-cache)'`),
      loading: sh(`curl -s -G ${URL0}/menu --data-urlencode "q=라" | grep -o -E '메뉴를 불러오는 중이에요…|<div hidden id="S:0">|<a href="/menu/[0-9]*">[^<]*</a>'`),
    };
    await shot(browser, 'p_ra', '/menu?q=' + encodeURIComponent('라'));
    // a page that is still waiting for the menus: the response is held after the shell
    res.start.log = log(st).slice(at);
    res.start.fullLog = log(st);
    await kill(st);
  },

  async errors() {
    const E = (res.errors = res.errors || {});
    for (const s of ['noawait', 'arr', 'nouseclient', 'noloading', 'debounce']) {
      const files = applyState(s);
      fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
      E[s] = { files, build: npm(['run', 'build']) };
      console.log('build', s, E[s].build.code);
    }
    applyState('s108');
  },

  async node() {
    const nd = path.join(__dirname, 'node');
    res.node = {};
    for (const f of ['params.mjs', 'debounce.mjs', 'emptyq.mjs']) {
      const r = spawnSync('node', [path.join(nd, f)], { encoding: 'utf8' });
      res.node[f] = { src: fs.readFileSync(path.join(nd, f), 'utf8'), out: r.stdout + r.stderr };
    }
  },
};

(async () => {
  const want = process.argv.slice(2);
  const run = want.length ? want : Object.keys(STEPS);
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  Object.assign(res, { node_v: process.version, next: pkg('next'), react: pkg('react'), typescript: pkg('typescript'), tailwind: pkg('tailwindcss'), port: PORT, proj: PROJ });
  const browser = await chromium.launch();
  try {
    for (const s of run) { console.log('== step', s); await STEPS[s](browser); fs.writeFileSync(RESF, JSON.stringify(res, null, 1)); }
  } finally {
    await browser.close();
    applyState('s108');
    fs.writeFileSync(RESF, JSON.stringify(res, null, 1));
  }
})();
