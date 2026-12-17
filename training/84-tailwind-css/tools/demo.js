// Runs the chapter (84) for real and saves what the student sees.
// 1. /Users/haneul/my-cafe is made fresh with `npm create vite@latest my-cafe -- --template react-ts`,
//    then `npm install` and `npm install tailwindcss @tailwindcss/vite` (outputs kept, colors included).
// 2. The setup step: vite.config.ts gets tailwindcss(), src/index.css becomes one @import line,
//    App.tsx drops the template. Every file is saved with Prettier 3.8.1 the way VS Code does.
// 3. `npm run dev` starts Vite once (its output is kept). Each scene of scenes.js is written into the project,
//    Vite reloads it, and Chromium (Playwright, Korean locale, 480 css px wide, 2x) takes a screenshot.
//    Console messages come from Playwright. Elements' computed padding and colors are read with getComputedStyle.
// 4. Scenes marked tsc run `npx tsc -b` for the red-line error the editor shows.
// Saves tools/out/res.json and tools/out/shots/*.png. Usage (chapter folder): node tools/demo.js
const { chromium } = require('playwright');
const { execSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const { scenes } = require('./scenes');
const HOME = '/Users/haneul';
const PROJ = path.join(HOME, 'my-cafe');
const OUT = path.join(__dirname, 'out');
const SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });
const ENV = { ...process.env, FORCE_COLOR: '1', npm_config_update_notifier: 'false', npm_config_fund: 'true' };
const res = { term: {}, scenes: {}, files: {} };

function run(cmd, cwd, key) {
  const r = spawnSync('bash', ['-lc', cmd], { cwd, env: ENV, encoding: 'utf8' });
  const out = (r.stdout || '') + (r.stderr || '');
  if (key) res.term[key] = { cmd, out, code: r.status };
  return out;
}
const pretty = f => run(`npx -y prettier@3.8.1 --write ${f}`, PROJ);
const rd = f => fs.readFileSync(path.join(PROJ, f), 'utf8');
const wr = (f, s) => fs.writeFileSync(path.join(PROJ, f), s);

fs.rmSync(PROJ, { recursive: true, force: true });
run('npm create vite@latest my-cafe -- --template react-ts </dev/null', HOME, 'create');
run('npm install', PROJ, 'install');
run('npm install tailwindcss @tailwindcss/vite', PROJ, 'twinstall');
res.files.package = rd('package.json');
const TEMPLATE = { 'vite.config.ts': rd('vite.config.ts'), 'src/index.css': rd('src/index.css'), 'src/App.tsx': rd('src/App.tsx'), 'src/main.tsx': rd('src/main.tsx'), 'src/App.css': rd('src/App.css') };
res.files.template = TEMPLATE;
// the setup step, as the official guide says
const SETUP = {
  'vite.config.ts': TEMPLATE['vite.config.ts'].replace("import { defineConfig } from 'vite'", "import { defineConfig } from 'vite'\nimport tailwindcss from '@tailwindcss/vite'").replace('plugins: [react()]', 'plugins: [react(), tailwindcss()]'),
  'src/index.css': '@import "tailwindcss";\n',
};
res.files.setupRaw = SETUP;
const FILES = ['vite.config.ts', 'src/index.css', 'src/App.tsx'];

function apply(sc) {
  const want = { 'vite.config.ts': SETUP['vite.config.ts'], 'src/index.css': SETUP['src/index.css'] };
  for (const [f, s] of Object.entries(sc.files)) {
    if (s === 'TEMPLATE') want[f] = TEMPLATE[f];
    else if (s.startsWith('SAME:')) want[f] = scenes.find(x => x.name === s.slice(5)).files[f];
    else want[f] = s;
  }
  if (!('src/App.css' in sc.files) && fs.existsSync(path.join(PROJ, 'src/App.css'))) fs.rmSync(path.join(PROJ, 'src/App.css'));
  const saved = {};
  for (const [f, s] of Object.entries(want)) {
    const before = fs.existsSync(path.join(PROJ, f)) ? rd(f) : null;
    wr(f, s);
    if (s.trim()) pretty(f);
    saved[f] = rd(f);
    if (before !== null && before === saved[f]) wr(f, saved[f]);
  }
  return saved;
}

(async () => {
  // first save of the setup files, then start the dev server like the class does
  const first = apply({ files: { 'src/App.tsx': scenes.find(s => s.name === 'first').files['src/App.tsx'] } });
  res.files.setup = first;
  const dev = spawn('bash', ['-lc', 'npm run dev'], { cwd: PROJ, env: ENV });
  let devOut = '';
  dev.stdout.on('data', d => (devOut += d));
  dev.stderr.on('data', d => (devOut += d));
  await new Promise(r => setTimeout(r, 4000));
  res.term.dev = { cmd: 'npm run dev', out: devOut.split('\n').slice(0, 12).join('\n') };
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 480, height: 640 }, deviceScaleFactor: 2, locale: 'ko-KR' });
  const page = await ctx.newPage();
  let logs = [];
  page.on('console', m => logs.push({ type: m.type(), text: m.text() }));
  for (const sc of scenes) {
    const saved = apply(sc);
    await new Promise(r => setTimeout(r, 1500));
    logs = [];
    await page.goto('http://localhost:5173/', { waitUntil: 'networkidle' });
    await page.waitForTimeout(700);
    await page.mouse.move(470, 630);
    const info = await page.evaluate(() => {
      const els = [...document.querySelectorAll('#root *')];
      return { h: document.documentElement.scrollHeight, els: els.map(el => { const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
        return { tag: el.tagName.toLowerCase(), cls: el.getAttribute('class') || '', text: el.children.length ? '' : el.textContent, rect: [b.x, b.y, b.width, b.height],
          pad: cs.padding, margin: cs.margin, color: cs.color, bg: cs.backgroundColor, fs: cs.fontSize, radius: cs.borderRadius }; }) };
    });
    const shot = sc.name + '.png';
    await page.screenshot({ path: path.join(SHOTS, shot), fullPage: true });
    const r = { files: saved, shot, info, logs };
    if (sc.hover) {
      await page.hover(sc.hover);
      await page.waitForTimeout(400);
      r.hoverShot = sc.name + '-hover.png';
      await page.screenshot({ path: path.join(SHOTS, r.hoverShot), fullPage: true });
      r.hoverBg = await page.$eval(sc.hover, el => getComputedStyle(el).backgroundColor);
    }
    if (sc.tsc) r.tsc = run('npx tsc -b', PROJ).replace(/\x1b\[[0-9;]*m/g, '');
    res.scenes[sc.name] = r;
    console.log(sc.name, logs.length, 'logs');
  }
  // the generated CSS: which rules exist for a scene (used on the "only what you use" slide)
  await browser.close();
  dev.kill('SIGTERM');
  spawnSync('bash', ['-lc', 'pkill -f "vite" || true']);
  // build once to measure the CSS file Tailwind made for the final page
  res.term.build = { cmd: 'npm run build', out: run('npm run build', PROJ) };
  const dist = path.join(PROJ, 'dist/assets');
  const css = fs.readFileSync(path.join(dist, fs.readdirSync(dist).find(f => f.endsWith('.css'))), 'utf8');
  res.css = { bytes: css.length, has: Object.fromEntries(['.p-6', '.p-7', '.bg-amber-50', '.bg-amber-300', '.text-amber-900', '.text-red-600', '.hover\\:bg-amber-100'].map(c => [c.replaceAll('\\', ''), css.includes(c + '{') || css.includes(c + ' {') || css.includes(c + ':')])) };
  fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  console.log('done');
})();
