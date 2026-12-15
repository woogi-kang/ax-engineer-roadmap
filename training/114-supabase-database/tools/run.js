// Runs every step of the deck (114) for real without a browser and saves what the student sees in the terminal, in the
// SQL Editor and in the HTML the Next server sends. tools/demo.js adds the browser screenshots later.
// 1. PROJ is the next-cafe of 95~99 with `npm install @supabase/supabase-js @supabase/ssr` done (114 slide 2-1).
//    SB is a folder with a Supabase CLI project (`npx supabase init`), its stack started with `npx supabase start`.
//    The cloud project of 113 and this local stack run the same Postgres and the same Data API (PostgREST), so the
//    SQL results, supabase-js results and error messages are the ones the student meets in the cloud.
// 2. .env.local in PROJ gets NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY from
//    `npx supabase status -o env` (113 put the cloud project's two values there the same way).
// 3. Each step of tools/pages/scenarios.json runs SQL steps as the postgres role (what the SQL Editor runs as) with
//    psql inside the database container, runs supabase-js scripts with `node --env-file=.env.local try.mjs` in PROJ,
//    swaps the files under app/, components/, data/ and lib/ for a state (saved through Prettier 3.8.1, checked with
//    `npx tsc --noEmit`), and asks one `npm run dev` for pages with fetch (the HTML the browser would receive).
// Saves tools/out/res.json. Usage (chapter folder): python3 tools/pages.py && node tools/run.js
const { execFileSync, spawn, spawnSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const PROJ = process.env.PROJ || path.join(os.homedir(), 'next-cafe');
const SB = process.env.SB || path.join(os.homedir(), 'sb');
const DBC = process.env.DBC || 'supabase_db_' + path.basename(SB);       // the database container of the stack
const PORT = process.env.PORT || '3000';
const NODEBIN = process.env.NODEBIN || '/tmp/n26/node_modules/node/bin';   // Node.js 26.14.0, the class version
const PAGES = path.join(__dirname, 'pages');
const OUT = path.join(__dirname, 'out');
fs.mkdirSync(OUT, { recursive: true });
const SC = JSON.parse(fs.readFileSync(path.join(PAGES, 'scenarios.json'), 'utf8'));
const SQL = JSON.parse(fs.readFileSync(path.join(PAGES, 'sql.json'), 'utf8'));
const JS = JSON.parse(fs.readFileSync(path.join(PAGES, 'scripts.json'), 'utf8'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const strip = (s) => s.replace(/\x1b\[[0-9;]*m/g, '');
const ENV = { ...process.env, PATH: NODEBIN + ':' + process.env.PATH, NEXT_TELEMETRY_DISABLED: '1' };

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    return d.isDirectory() ? walk(p, base) : [path.relative(base, p)];
  });
}

// ---------- SQL Editor: psql as postgres ----------
function sql(key) {
  const r = spawnSync('docker', ['exec', '-i', DBC, 'psql', '-U', 'postgres', '-d', 'postgres'], { input: SQL[key] + '\n', encoding: 'utf8' });
  return { key, sql: SQL[key], out: r.stdout, err: r.stderr };
}

// ---------- supabase-js scripts ----------
function script(key) {
  const file = path.join(PROJ, 'try.mjs');
  fs.writeFileSync(file, JS[key]);
  execFileSync('prettier', ['--write', file], { stdio: 'ignore' });
  const code = fs.readFileSync(file, 'utf8');
  const r = spawnSync(path.join(NODEBIN, 'node'), ['--env-file=.env.local', 'try.mjs'], { cwd: PROJ, encoding: 'utf8', env: ENV });
  fs.rmSync(file);
  return { key, code, out: r.stdout, err: r.stderr, status: r.status };
}

// ---------- project files ----------
const DIRS = ['app', 'components', 'data', 'lib'];
const KEEP = new Set(['app/globals.css', 'app/favicon.ico']);
let current = null;
function applyState(name) {
  const dir = path.join(PAGES, name);
  const want = walk(dir);
  const have = DIRS.flatMap((d) => walk(path.join(PROJ, d)).map((f) => d + '/' + f));
  for (const f of have) if (!want.includes(f) && !KEEP.has(f)) fs.rmSync(path.join(PROJ, f));
  const clean = (p) => { if (!fs.existsSync(p)) return; for (const c of fs.readdirSync(p)) { const q = path.join(p, c); if (fs.statSync(q).isDirectory()) { clean(q); if (!fs.readdirSync(q).length) fs.rmdirSync(q); } } };
  for (const d of DIRS) clean(path.join(PROJ, d));
  const files = {};
  for (const f of want) {
    const to = path.join(PROJ, f);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(path.join(dir, f), to);
    if (/\.(tsx?|json)$/.test(f)) execFileSync('prettier', ['--write', to], { stdio: 'ignore' });
    files[f] = fs.readFileSync(to, 'utf8');
  }
  let tsc = '';
  try { execFileSync('npx', ['tsc', '--noEmit'], { cwd: PROJ, env: ENV, stdio: 'pipe' }); } catch (e) { tsc = strip(e.stdout.toString()); }
  current = name;
  return { files, tsc };
}

// the words a reader sees on the page, in order (h1, h2, p, span, li, button, input placeholder), from the HTML
function words(html) {
  const body = html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<template[\s\S]*?<\/template>/g, '').replace(/<!-- -->/g, '');
  const out = [];
  const re = /<(h1|h2|p|span|li|button|a)\b[^>]*>([^<]*)(?=<)|<input\b[^>]*placeholder="([^"]*)"/g;
  let m;
  while ((m = re.exec(body))) {
    const t = (m[2] || '').trim();
    if (m[3]) out.push({ tag: 'input', text: m[3] });
    else if (t) out.push({ tag: m[1], text: t });
  }
  return out;
}

// texts the server sent in the React Server Component payload (parts the browser draws after the HTML, such as
// not-found.tsx and error.tsx inside a loading boundary)
function payload(html) {
  const out = [];
  const re = /\\"children\\":\\"([^\\"]*[가-힣][^\\"]*)\\"/g;
  let m;
  while ((m = re.exec(html))) if (!out.includes(m[1])) out.push(m[1]);
  return out;
}

(async () => {
  const pkg = (n) => JSON.parse(fs.readFileSync(path.join(PROJ, 'node_modules', n, 'package.json'))).version;
  const res = { prettier: execFileSync('prettier', ['--version']).toString().trim(), node: execFileSync(path.join(NODEBIN, 'node'), ['-v']).toString().trim(),
                npm: execFileSync('npm', ['-v'], { env: ENV }).toString().trim(),
                next: pkg('next'), react: pkg('react'), typescript: pkg('typescript'), tailwind: pkg('tailwindcss'),
                supabaseJs: pkg('@supabase/supabase-js'), ssr: pkg('@supabase/ssr'), postgrest: pkg('@supabase/postgrest-js'),
                cli: execFileSync('npx', ['supabase', '--version'], { cwd: SB, env: ENV }).toString().trim(),
                postgres: spawnSync('docker', ['exec', DBC, 'psql', '-U', 'postgres', '-tAc', 'show server_version'], { encoding: 'utf8' }).stdout.trim(),
                steps: {} };
  // 113's .env.local, from the running stack
  const st = execFileSync('npx', ['supabase', 'status', '-o', 'env'], { cwd: SB, env: ENV }).toString();
  const v = (k) => (st.match(new RegExp('^' + k + '="?([^"\\n]*)"?', 'm')) || [])[1];
  fs.writeFileSync(path.join(PROJ, '.env.local'), `NEXT_PUBLIC_SUPABASE_URL=${v('API_URL')}\nNEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=${v('PUBLISHABLE_KEY')}\n`);
  res.install = fs.existsSync(path.join(OUT, 'npm-install.txt')) ? fs.readFileSync(path.join(OUT, 'npm-install.txt'), 'utf8') : '';
  res.states = {};
  const s99 = applyState('s99');
  res.states.s99 = s99;
  fs.rmSync(path.join(PROJ, '.next'), { recursive: true, force: true });
  const dev = spawn('npm', ['run', 'dev', '--', '-p', PORT], { cwd: PROJ, detached: true, env: ENV });
  let devLog = '';
  dev.stdout.on('data', (d) => { devLog += d; });
  dev.stderr.on('data', (d) => { devLog += d; });
  for (let i = 0; i < 150 && !strip(devLog).includes('Ready'); i++) await sleep(200);
  res.devBanner = strip(devLog);
  try {
    for (const step of SC.run) {
      const rec = { sql: [], js: [], get: {}, after: [] };
      for (const k of step.db || []) rec.sql.push(sql(k));
      for (const k of step.js || []) rec.js.push(script(k));
      if (step.state) {
        if (current !== step.state || !res.states[step.state]) {
          res.states[step.state] = applyState(step.state);
          await sleep(2500);
        }
        rec.state = step.state;
      }
      for (const url of step.get || []) {
        let r = null, at = 0;
        for (let k = 0; k < 2; k++) {
          at = devLog.length;   // the first ask after a file swap may hit the old build: keep the second
          const t0 = Date.now();
          const resp = await fetch(`http://localhost:${PORT}${url}`).catch((e) => ({ status: 0, text: async () => String(e) }));
          const html = await resp.text();
          r = { status: resp.status, ms: Date.now() - t0, html, words: words(html), payload: payload(html) };
          if (k === 0) await sleep(800);
        }
        await sleep(800);
        r.dev = strip(devLog.slice(at));
        rec.get[url] = r;
      }
      for (const k of step.db_after || []) rec.after.push(sql(k));
      res.steps[step.id] = rec;
      console.log(step.id, Object.entries(rec.get).map(([u, g]) => `${u} ${g.status}`).join(' '), rec.js.map((j) => j.key).join(','));
    }
  } finally {
    try { process.kill(-dev.pid, 'SIGTERM'); } catch (e) {}
    res.devAll = strip(devLog);
    fs.writeFileSync(path.join(OUT, 'res.json'), JSON.stringify(res, null, 1));
  }
})();
