// Runs every snippet the deck shows, the way a student would, and saves what they would see.
// 1. Setup: a fresh ~/ts-basics (~ is /Users/haneul so paths look like a student's Mac) with `npm init -y` and
//    `npm install -D typescript`; their real output is kept for the setup slide.
// 2. Every tools/snippets/NAME.ts (or .js) is formatted by Prettier the way VS Code does on save (tools/out/NAME.*),
//    copied to ~/ts-basics/main.ts (main.js) and checked with `npx tsc --noEmit main.ts` inside a pseudo terminal
//    (`script`), so tsc prints its colored "pretty" form exactly as the VS Code terminal shows it.
//    The same check with `--pretty false` gives one line per error (line, column, code, message) for the
//    red squiggles drawn on the editor; the squiggle length is read from the ~~~ line of the pretty form.
//    Then `node main.ts` (main.js) runs with FORCE_COLOR=1. Node.js 22.18 and later run a .ts file by
//    erasing the types; nothing is checked.
// 3. emit: `npx tsc main.ts` on min-ok writes main.js; its text and `ls` are kept.
// 4. React: ~/my-cafe made by `npm create vite@latest my-cafe -- --template react-ts`, one type error put into
//    src/App.tsx, then `npm run dev` (stopped after it is ready) and `npm run build` in a pseudo terminal.
// Saves tools/out/ts.json. Usage (chapter folder): node tools/demo.js [snippet name]
const { execFileSync, spawnSync, spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const SN = path.join(__dirname, 'snippets');
const OUT = path.join(__dirname, 'out');
const HOME = '/Users/haneul';
const DIR = path.join(HOME, 'ts-basics');
const ENV = { ...process.env, HOME, TERM: 'xterm-256color', COLUMNS: '100', npm_config_update_notifier: 'false', npm_config_fund: 'false' };
fs.mkdirSync(OUT, { recursive: true });

// Runs a shell command inside a pseudo terminal; returns what the terminal showed (\r\n made \n).
function tty(cmd, cwd, env = {}) {
  const r = spawnSync('script', ['-qec', cmd, '/dev/null'], { cwd, encoding: 'utf8', env: { ...ENV, ...env } });
  // npm's spinner (\x1b[1G\x1b[0K then one of \\|/-) and vite's clear-screen are terminal noise: dropped.
  const out = r.stdout.replace(/\r\n/g, '\n').replace(/\r/g, '').replace(/\x1b\[1G\x1b\[0K[\\|\/-]?/g, '').replace(/\x1b\[1;1H\x1b\[0J/g, '');
  return { out, status: r.status };
}

const only = process.argv[2];
const res = only && fs.existsSync(path.join(OUT, 'ts.json')) ? JSON.parse(fs.readFileSync(path.join(OUT, 'ts.json'), 'utf8')) : { snippets: {} };
res.nodeV = spawnSync('node', ['-v'], { encoding: 'utf8' }).stdout;
res.prettier = execFileSync('prettier', ['--version']).toString().trim();

if (!only) {
  fs.rmSync(DIR, { recursive: true, force: true });
  fs.mkdirSync(DIR, { recursive: true });
  res.setup = {
    init: tty('npm init -y', DIR).out,
    install: tty('npm install -D typescript', DIR).out,
    version: tty('npx tsc -v', DIR).out,
    pkg: fs.readFileSync(path.join(DIR, 'package.json'), 'utf8'),
  };
}
res.tscV = tty('npx tsc -v', DIR).out.trim();

function diags(plain, pretty) {
  // main.ts(5,19): error TS2345: message   +   the ~~~ under the code in the pretty form
  const ds = [];
  for (const l of plain.split('\n')) {
    const m = l.match(/^main\.[jt]s\((\d+),(\d+)\): error (TS\d+): (.*)$/);
    if (m) ds.push({ line: +m[1], col: +m[2], code: m[3], msg: m[4] });
  }
  const P = pretty.replace(/\x1b\[[0-9;?]*[A-Za-z]/g, '').split('\n');
  let k = 0;
  for (let i = 0; i < P.length; i++) {
    if (/^main\.[jt]s:\d+:\d+ - error/.test(P[i])) {
      const t = P.slice(i + 1, i + 8).find(x => /~/.test(x));
      if (ds[k]) ds[k].len = t ? (t.match(/~+/) || [''])[0].length : 1;
      k++;
    }
  }
  return ds;
}

for (const f of fs.readdirSync(SN).filter(f => /\.(ts|js)$/.test(f)).sort()) {
  const name = f.replace(/\.(ts|js)$/, '');
  if (only && name !== only) continue;
  const ext = path.extname(f);
  const raw = fs.readFileSync(path.join(SN, f), 'utf8');
  fs.copyFileSync(path.join(SN, f), path.join(OUT, f));
  const pr = spawnSync('prettier', ['--write', path.join(OUT, f)], { encoding: 'utf8' });
  const code = fs.readFileSync(path.join(OUT, f), 'utf8');
  const main = 'main' + ext;
  for (const x of ['main.ts', 'main.js']) fs.rmSync(path.join(DIR, x), { force: true });
  fs.writeFileSync(path.join(DIR, main), code);
  const r = { raw, code, changed: raw !== code, prettierErr: pr.status ? pr.stderr : '', file: main };
  if (ext === '.ts') {
    const t = tty(`npx tsc --noEmit ${main}`, DIR);
    const plain = spawnSync('npx', ['tsc', '--noEmit', '--pretty', 'false', main], { cwd: DIR, encoding: 'utf8', env: ENV });
    r.tsc = t.out; r.tscStatus = t.status;
    r.diags = diags(plain.stdout, t.out);
  }
  const n = spawnSync('node', [main], { cwd: DIR, encoding: 'utf8', env: { ...ENV, FORCE_COLOR: '1' } });
  r.node = n.stdout; r.nodeErr = n.stderr; r.nodeStatus = n.status;
  res.snippets[name] = r;
  console.log(name.padEnd(14), 'tsc', r.tscStatus ?? '-', (r.diags || []).map(d => `${d.line}:${d.col}+${d.len} ${d.code}`).join(' '), '| node', n.status, n.stdout.replace(/\x1b\[[0-9;]*m/g, '').trim().replace(/\n/g, ' / ').slice(0, 90), n.stderr ? 'ERR ' + (n.stderr.split('\n').find(l => /Error/.test(l)) || '') : '');
}

if (!only) {
  // emit: tsc without --noEmit writes main.js beside main.ts
  for (const x of ['main.ts', 'main.js']) fs.rmSync(path.join(DIR, x), { force: true });
  fs.writeFileSync(path.join(DIR, 'main.ts'), res.snippets['min-ok'].code);
  const t = tty('npx tsc main.ts', DIR);
  res.emit = { tsc: t.out, status: t.status, js: fs.readFileSync(path.join(DIR, 'main.js'), 'utf8'), ls: tty('ls', DIR).out };
  fs.rmSync(path.join(DIR, 'main.js'), { force: true });

  // React project from 81 with one type error in App.tsx
  const CAFE = path.join(HOME, 'my-cafe');
  fs.rmSync(CAFE, { recursive: true, force: true });
  execFileSync('npm', ['create', 'vite@latest', 'my-cafe', '--', '--template', 'react-ts', '--no-interactive'], { cwd: HOME, env: ENV, stdio: 'ignore' });
  execFileSync('npm', ['install'], { cwd: CAFE, env: ENV, stdio: 'ignore' });
  const app = path.join(CAFE, 'src', 'App.tsx');
  let src = fs.readFileSync(app, 'utf8');
  src = src.replace("  const [count, setCount] = useState(0)\n", "  const [count, setCount] = useState(0)\n  const shop: string = 1004\n")
           .replace('<h1>Get started</h1>', '<h1>{shop}</h1>');
  fs.writeFileSync(app, src);
  const lines = src.split('\n');
  res.react = { app: src, errLine: lines.findIndex(l => l.includes('const shop')) + 1 };
  // dev: start, wait until ready, stop
  const dev = tty('timeout 6 npm run dev', CAFE);
  res.react.dev = dev.out;
  const b = tty('npm run build', CAFE);
  res.react.build = b.out; res.react.buildStatus = b.status;
  res.react.pkg = JSON.parse(fs.readFileSync(path.join(CAFE, 'package.json'), 'utf8')).devDependencies.typescript;
  console.log('react build exit', b.status);
}
fs.writeFileSync(path.join(OUT, 'ts.json'), JSON.stringify(res, null, 1));
