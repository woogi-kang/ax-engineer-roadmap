// Runs everything deck 105 (useActionState로 결과와 오류 보여 주기) shows on a real next-cafe and saves it to
// tools/out/res.json and tools/out/shots/.
// 1. PROJ is the project 95 made with `npx create-next-app@latest next-cafe` (Next.js 16.5.1, React 19.3.1, Zod 4.6.7
//    already in node_modules). tools/pages.py writes the states; a state is its base (104's or 105's tools/start) with
//    the state's own files on top (tools/pages/NAME) and some files removed (tools/pages/states.json).
// 2. Steps, in order: 104's form (a valid menu, curl with bad values, a double submit with a 2 s wait), the smallest
//    example (the message, the hidden fields, the answer of a post without JS, the previous state in the log), the end
//    shape (the four bad values, the valid one, curl again), the gray button, inputs without defaultValue,
//    useFormStatus in the same component, the old action shape in dev and build, a missing "use client", the end
//    shape's build, the Zod schema alone (tools/zod-demo.cjs) and tsc.
// Google Fonts cannot be reached here, so dev and build get NEXT_FONT_GOOGLE_MOCKED_RESPONSES (a stand-in font file
// that is never served; the browser draws the Linux fallback font). Usage (chapter folder):
//   python3 tools/pages.py && PROJ=~/next-cafe PORT=3105 node tools/demo.js
const { chromium } = require('playwright');
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const PROJ = process.env.PROJ || path.join(os.homedir(), 'next-cafe');
const PORT = process.env.PORT || '3105';
const HOST = 'http://localhost:' + PORT;
const HERE = __dirname;
const PAGES = path.join(HERE, 'pages');
const BASES = { 104: path.join(HERE, '..', '..', '104-next-server-actions', 'tools', 'start'), 105: path.join(HERE, 'start') };
const META = JSON.parse(fs.readFileSync(path.join(PAGES, 'states.json'), 'utf8'));
const OUT = path.join(HERE, 'out');
const SHOTS = path.join(OUT, 'shots');
if ((process.env.STEPS || 'dev').includes('dev')) fs.rmSync(SHOTS, { recursive: true, force: true });
fs.mkdirSync(SHOTS, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '').replace(/\r/g, '');
const FONT_PORT = 31105;
const MOCK = path.join(os.tmpdir(), 'deck105-fontmock.js');
fs.writeFileSync(MOCK, `const css = (fam) => "@font-face { font-family: '" + fam + "'; font-style: normal; font-weight: 400; font-display: swap; src: url(http://127.0.0.1:${FONT_PORT}/fake.woff2) format('woff2'); }\\n";
module.exports = { "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@100..900&display=swap": css("Noto Sans KR"),
  "https://fonts.googleapis.com/css2?family=Jua:wght@400&display=swap": css("Jua") };\n`);
// build fetches the font file: a stand-in server answers with a few bytes (the browser then falls back to a system font)
const fontServer = require('http').createServer((q, r) => { r.writeHead(200, { 'Content-Type': 'font/woff2' }); r.end(Buffer.from('wOF2' + '\0'.repeat(60))); });
fontServer.listen(FONT_PORT, '127.0.0.1');
// STEPS=builds,zod reruns only those parts and keeps the rest of res.json
const STEPS = (process.env.STEPS || 'dev,builds,zod').split(',');
const ENV = { ...process.env, NEXT_TELEMETRY_DISABLED: '1', FORCE_COLOR: '0', NEXT_FONT_GOOGLE_MOCKED_RESPONSES: MOCK };
const RESF = path.join(OUT, 'res.json');
const res = process.env.STEPS && fs.existsSync(RESF) ? JSON.parse(fs.readFileSync(RESF, 'utf8')) : { steps: {}, files: {}, port: PORT };

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

function applyState(name) {
  const m = META[name];
  for (const d of ['app', 'components', 'data', 'lib', 'stores', '.next']) fs.rmSync(path.join(PROJ, d), { recursive: true, force: true });
  for (const d of ['app', 'components', 'data']) fs.cpSync(path.join(BASES[m.base], d), path.join(PROJ, d), { recursive: true });
  for (const f of m.drop) fs.rmSync(path.join(PROJ, f), { force: true });
  for (const f of m.files) fs.copyFileSync(path.join(PAGES, name, f), path.join(PROJ, f));
  const files = {};
  for (const f of ['app/admin/actions.ts', 'app/admin/page.tsx', 'components/MenuForm.tsx', 'components/SubmitButton.tsx']) {
    if (fs.existsSync(path.join(PROJ, f))) files[f] = fs.readFileSync(path.join(PROJ, f), 'utf8');
  }
  res.files[name] = files;
}
const menusJson = () => fs.readFileSync(path.join(PROJ, 'data/menus.json'), 'utf8');

function run(cmd, args, opts = {}) {
  const r = spawnSync(cmd, args, { cwd: PROJ, env: ENV, encoding: 'utf8', timeout: 900000, ...opts });
  return { code: r.status, out: strip((r.stdout || '') + (r.stderr || '')) };
}
function curl(args) { return run('curl', ['-s', ...args]).out; }
// next build fetches the font from the fake font server in this process, so it must not block the event loop.
function runAsync(cmd, args) {
  return new Promise((ok) => {
    const p = spawn(cmd, args, { cwd: PROJ, env: ENV });
    let out = '';
    p.stdout.on('data', (d) => { out += d; });
    p.stderr.on('data', (d) => { out += d; });
    p.on('close', (code) => ok({ code, out: strip(out) }));
  });
}

async function dev() {
  const p = spawn('npx', ['next', 'dev', '-p', PORT], { cwd: PROJ, detached: true, env: ENV });
  const box = { p, log: '' };
  p.stdout.on('data', (d) => { box.log += d; });
  p.stderr.on('data', (d) => { box.log += d; });
  for (let i = 0; i < 600 && !strip(box.log).includes('Ready'); i++) await sleep(200);
  await sleep(500);
  // compile /admin once before anything is measured
  spawnSync('curl', ['-s', '-o', '/dev/null', '--max-time', '240', HOST + '/admin']);
  box.at = box.log.length;
  return box;
}
async function kill(box) { try { process.kill(-box.p.pid, 'SIGTERM'); } catch (e) {} await sleep(1500); }
const since = (box) => strip(box.log.slice(box.at));

let browser;
async function page(opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: 760, height: 620 }, deviceScaleFactor: 2, locale: 'ko-KR', javaScriptEnabled: opts.js !== false });
  const pg = await ctx.newPage();
  pg.setDefaultTimeout(240000);
  await pg.goto(HOST + '/admin', { waitUntil: 'load', timeout: 240000 });
  await sleep(1200);
  return { ctx, pg };
}
async function fill(pg, name, price) {
  await pg.fill('input[name=name]', name);
  await pg.fill('input[name=price]', price);
}
function domOf(pg) {
  return pg.evaluate(() => {
    const r = (n) => { const b = n.getBoundingClientRect(); return [b.x + window.scrollX, b.y + window.scrollY, b.width, b.height]; };
    const pick = (sel) => [...document.querySelectorAll(sel)].map((n) => ({ text: (n.value !== undefined && n.tagName === 'INPUT' ? n.value : n.textContent.trim()).slice(0, 60), rect: r(n), disabled: !!n.disabled, cls: n.className && n.className.baseVal === undefined ? n.className : '' }));
    return { input: pick('main input'), button: pick('main button'), p: pick('main p'), li: pick('main li'), form: pick('main form'), h1: pick('main h1'), body: document.body.scrollHeight };
  });
}
async function shot(pg, name) {
  await pg.screenshot({ path: path.join(SHOTS, name + '.png') });
  res.steps[name] = { dom: await domOf(pg) };
  console.log('shot', name);
}
function hiddenFields(html) {
  const form = (html.match(/<form[\s\S]*?<\/form>/) || [''])[0];
  return [...form.matchAll(/<input type="hidden" name="([^"]*)"(?: value="([^"]*)")?\/>/g)].map((m) => [m[1], (m[2] || '').replace(/&quot;/g, '"').replace(/&amp;/g, '&')]);
}
function postNoJs(name, price, fields) {
  const args = ['-H', 'Origin: ' + HOST, HOST + '/admin'];
  for (const [k, v] of fields) args.push('--form-string', k + '=' + v);
  args.push('--form-string', 'name=' + name, '--form-string', 'price=' + price);
  return curl(args);
}
const formLines = (html) => ((html.match(/<form[\s\S]*?<\/form>/) || [''])[0]).replace(/></g, '>\n<').split('\n');
const resetMenus = async (name) => {
  fs.copyFileSync(path.join(BASES[META[name].base], 'data/menus.json'), path.join(PROJ, 'data/menus.json'));
  curl([HOST + '/api/revalidate/menus']);
  await sleep(500);
};

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  Object.assign(res, { node: execFileSync('node', ['-v']).toString().trim(), next: pkg('next'), react: pkg('react'), zod: pkg('zod'), typescript: pkg('typescript') });
  browser = await chromium.launch();
  try {
    if (STEPS.includes('dev')) await devSteps();
    if (STEPS.includes('builds')) {
      applyState('oldsig');
      res.buildOld = await runAsync('npm', ['run', 'build']);
      console.log('build oldsig', res.buildOld.code);
      applyState('nouse');
      res.buildNoUse = await runAsync('npm', ['run', 'build']);
      console.log('build nouse', res.buildNoUse.code);
      applyState('final');
      res.buildFinal = await runAsync('npm', ['run', 'build']);
      console.log('build final', res.buildFinal.code);
    }
    if (STEPS.includes('zod')) {
      res.zod = {};
      for (const part of ['ok', 'bad', 'table', 'nocoerce', 'number', 'pipe']) res.zod[part] = run('node', [path.join(HERE, 'zod-demo.cjs'), part]).out;
      // A Zod 3 style option pasted into this Zod 4 project: tsc says what is wrong. The file is removed again.
      const OLD = 'import { z } from "zod";\n\nexport const OldSchema = z.object({\n  name: z.string({\n    invalid_type_error: "메뉴 이름은 글자로 적어 주세요",\n  }),\n});\n';
      fs.mkdirSync(path.join(PROJ, 'lib'), { recursive: true });
      fs.writeFileSync(path.join(PROJ, 'lib/zod-old.ts'), OLD);
      res.zod3 = { src: OLD, tsc: run('npx', ['tsc', '--noEmit']) };
      fs.rmSync(path.join(PROJ, 'lib/zod-old.ts'));
    }
  } finally {
    await browser.close();
    fontServer.close();
    applyState('final');
    fs.writeFileSync(RESF, JSON.stringify(res, null, 1));
  }
})();

async function devSteps() {
  let d;
  try {
    // ---------- 104: the form says nothing, curl gets through, a double submit saves twice ----------
    applyState('s104');
    d = await dev();
    let { ctx, pg } = await page();
    await shot(pg, 's104_empty');
    await fill(pg, '바닐라라떼', '5200');
    await shot(pg, 's104_filled');
    await pg.click('main button');
    await sleep(3000);
    await shot(pg, 's104_after');
    await ctx.close();
    res.s104AfterJson = menusJson();
    res.s104Log = since(d);
    await resetMenus('s104');
    const a104 = curl([HOST + '/admin']);
    res.s104Hidden = hiddenFields(a104);
    const aid = res.s104Hidden[0][0];
    const bad = (n, pr) => run('curl', ['-s', '-o', '/dev/null', '-w', '%{http_code}\n', '-H', 'Origin: ' + HOST, HOST + '/admin', '--form-string', aid + '=', '--form-string', 'name=' + n, '--form-string', 'price=' + pr]).out.trim();
    res.curl104 = [bad('', '-500'), bad('수상한메뉴', 'abc')];
    res.curl104Tail = run('tail', ['-n', '15', 'data/menus.json']).out;
    await sleep(800);
    ({ ctx, pg } = await page());
    await shot(pg, 's104_bad');
    await ctx.close();
    await kill(d);

    applyState('s104slow');
    d = await dev();
    ({ ctx, pg } = await page());
    await fill(pg, '바닐라라떼', '5200');
    await pg.click('main button');
    await sleep(150);
    await pg.click('main button');
    await sleep(6000);
    await shot(pg, 's104_double');
    await ctx.close();
    res.doubleLog = since(d);
    res.doubleJson = menusJson();
    await kill(d);

    // ---------- the smallest example ----------
    applyState('step2');
    d = await dev();
    const a2 = curl([HOST + '/admin']);
    res.step2Form = formLines(a2);
    res.step2Hidden = hiddenFields(a2);
    ({ ctx, pg } = await page());
    await fill(pg, '바닐라라떼', '5200');
    await shot(pg, 'step2_filled');
    await pg.click('main button');
    await sleep(3000);
    await shot(pg, 'step2_ok');
    await ctx.close();
    await resetMenus('step2');
    const ok2 = postNoJs('바닐라라떼', '5200', hiddenFields(curl([HOST + '/admin'])));
    res.step2NoJs = formLines(ok2);
    res.step2Json = menusJson();
    await kill(d);

    applyState('step2log');
    d = await dev();
    ({ ctx, pg } = await page());
    for (let k = 0; k < 2; k++) {
      await fill(pg, '바닐라라떼', '5200');
      await pg.click('main button');
      await sleep(3000);
    }
    await shot(pg, 'step2log_two');
    await ctx.close();
    res.prevLog = since(d);
    await kill(d);

    // ---------- the end shape ----------
    applyState('final');
    d = await dev();
    res.finalForm = formLines(curl([HOST + '/admin']));
    ({ ctx, pg } = await page());
    await shot(pg, 'final_empty');
    await ctx.close();
    const CASES = [['', '4500'], ['바닐라라떼', '-500'], ['바닐라라떼', '사천오백'], ['바닐라라떼', '4500.5'], [' ', '']];
    for (const [k, [n, pr]] of CASES.entries()) {
      ({ ctx, pg } = await page());
      await fill(pg, n, pr);
      await pg.click('main button');
      await sleep(3000);
      await shot(pg, 'final_case' + k);
      await ctx.close();
    }
    res.finalCaseJson = menusJson();
    res.finalNoJs = {};
    for (const [n, pr] of [['바닐라라떼', '사천오백'], ['', '-500']]) res.finalNoJs[n + '|' + pr] = formLines(postNoJs(n, pr, hiddenFields(curl([HOST + '/admin']))));
    // part 1's attack again, with the hidden fields this page has now
    const hf = hiddenFields(curl([HOST + '/admin']));
    res.finalHidden = hf;
    const atk = postNoJs('', '-500', hf);
    res.attack = (atk.match(/text-sm text-red-700">[^<]*/g) || []);
    res.attackCount = (menusJson().match(/"id"/g) || []).length;
    ({ ctx, pg } = await page());
    await fill(pg, '  바닐라라떼  ', '5200');
    await pg.click('main button');
    await sleep(3000);
    await shot(pg, 'final_ok');
    await ctx.close();
    res.finalOkJson = menusJson();
    res.finalLog = since(d);
    await kill(d);

    // ---------- the gray button, empty inputs, useFormStatus in the same component ----------
    applyState('slow');
    d = await dev();
    ({ ctx, pg } = await page());
    await fill(pg, '바닐라라떼', '5200');
    await pg.click('main button');
    await sleep(700);
    await shot(pg, 'slow_pending');
    await sleep(3500);
    await shot(pg, 'slow_done');
    await ctx.close();
    res.slowLog = since(d);
    await kill(d);

    applyState('nodefault');
    d = await dev();
    ({ ctx, pg } = await page());
    await fill(pg, '바닐라라떼', '사천오백');
    await pg.click('main button');
    await sleep(3000);
    await shot(pg, 'nodefault_err');
    await ctx.close();
    res.nodefaultNoJs = formLines(postNoJs('바닐라라떼', '사천오백', hiddenFields(curl([HOST + '/admin']))));
    await kill(d);

    applyState('same');
    d = await dev();
    ({ ctx, pg } = await page());
    await fill(pg, '바닐라라떼', '5200');
    await pg.click('main button');
    await sleep(700);
    await shot(pg, 'same_pending');
    await sleep(3500);
    await ctx.close();
    await kill(d);
    res.tscSame = run('npx', ['tsc', '--noEmit']);

    // ---------- the old action shape: dev and build ----------
    applyState('oldsig');
    d = await dev();
    ({ ctx, pg } = await page());
    await fill(pg, '바닐라라떼', '5200');
    await pg.click('main button');
    await sleep(5000);
    await shot(pg, 'oldsig_dev');
    const issues = pg.locator('[data-issues]').first();
    if (await issues.count()) { await issues.click(); await sleep(1500); await pg.screenshot({ path: path.join(SHOTS, 'oldsig_overlay.png') }); }
    await ctx.close();
    res.oldsigLog = since(d);
    await kill(d);
    d = null;
    res.packageJson = fs.readFileSync(path.join(PROJ, 'package.json'), 'utf8');
  } finally {
    if (d) await kill(d);
  }
}
