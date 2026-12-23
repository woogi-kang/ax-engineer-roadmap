// Takes the browser pictures of chapter 54 with the pre-installed Chromium (the same engine as Chrome).
// A tiny server on 127.0.0.1:3000 stands in for Live Preview's server and says the files are UTF-8.
// Only /bare/ answers like a server that does not say which encoding it uses ("Content-Type: text/html"),
// for the missing-charset slide, and /live/ adds the one script line Live Preview adds right after <head>
// (extension ms-vscode.live-server 0.4.20), for the page source slide.
// Usage (in the chapter folder): node tools/shots.js [names...]   PORT=3000 by default
// With names (for example: node tools/shots.js source cafe) only those pictures and their facts are renewed.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const OUT = path.join(__dirname, 'img');
fs.mkdirSync(OUT, { recursive: true });
const PORT = Number(process.env.PORT || 3000), BASE = 'http://127.0.0.1:' + PORT, ONLY = process.argv.slice(2);
const want = name => !ONLY.length || ONLY.includes(name);
const LIVE = '<script type="text/javascript" src="/___vscode_livepreview_injected_script"></script>';
const types = { '.html': 'text/html', '.txt': 'text/plain', '.json': 'application/json' };
const server = http.createServer((req, res) => {
  let u = decodeURIComponent(req.url.split('?')[0]);
  const bare = u.startsWith('/bare/');
  if (bare) u = u.slice(5);
  const live = u.startsWith('/live/');
  if (live) u = u.slice(5);
  const f = path.join(ROOT, u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end('Not found'); }
  const t = types[path.extname(f)] || 'application/octet-stream';
  res.writeHead(200, { 'Content-Type': bare ? t : t + '; charset=utf-8' });
  if (live && t === 'text/html') return res.end(fs.readFileSync(f, 'utf8').replace(/<head[^>]*>/, m => m + LIVE));
  fs.createReadStream(f).pipe(res);
});
const SHOTS = [
  ['memo', '/tools/pages/memo.txt'], ['tags', '/tools/pages/tags.html'], ['hello', '/tools/pages/hello.html'],
  ['profile', '/examples/profile/index.html'], ['flat', '/tools/pages/flat.html'],
  ['nocharset', '/bare/tools/pages/nocharset.html'], ['nocharset-utf8', '/tools/pages/nocharset.html'], ['unclosed', '/tools/pages/unclosed.html'],
  ['cafe', '/examples/cafe-site/index.html'], ['bodyflat', '/tools/pages/bodyflat.html'],
];
server.listen(PORT, '127.0.0.1', async () => {
  const b = await chromium.launch({ args: ['--lang=ko-KR'] });
  const pg = await b.newPage({ viewport: { width: 560, height: 230 }, deviceScaleFactor: 3, locale: 'ko-KR' });
  const info = ONLY.length ? JSON.parse(fs.readFileSync(path.join(OUT, 'info.json'), 'utf8')) : {};
  for (const [name, url] of SHOTS.filter(([name]) => want(name))) {
    await pg.goto(BASE + url);
    await pg.screenshot({ path: path.join(OUT, name + '.png') });
    info[name] = { url: 'http://127.0.0.1:3000' + url, title: await pg.title(), charset: await pg.evaluate(() => document.characterSet),
                   text: await pg.evaluate(() => document.body.innerText) };
  }
  // the same file opened by double click (file://): Chrome guesses the encoding itself
  if (want('nocharset-file')) {
  await pg.goto('file://' + path.join(ROOT, 'tools/pages/nocharset.html'));
  await pg.screenshot({ path: path.join(OUT, 'nocharset-file.png') });
  info['nocharset-file'] = { charset: await pg.evaluate(() => document.characterSet), text: await pg.evaluate(() => document.body.innerText) };
  }
  // page source (Ctrl+U), as Live Preview sends it
  if (want('source')) {
  await pg.setViewportSize({ width: 560, height: 300 });
  await pg.goto('view-source:' + BASE + '/live/examples/profile/index.html');
  await pg.screenshot({ path: path.join(OUT, 'source.png') });
  }
  // the h1 and p boxes, for the box picture
  if (!ONLY.length) {
  await pg.goto(BASE + '/examples/profile/index.html');
  info.boxes = await pg.evaluate(() => [...document.querySelectorAll('body, h1, p')].map(el => { const r = el.getBoundingClientRect(); return [el.tagName, r.x, r.y, r.width, r.height]; }));
  info.unclosedTree = await (async () => { await pg.goto(BASE + '/tools/pages/unclosed.html'); return pg.evaluate(() => document.body.innerHTML.trim()); })();
  }
  fs.writeFileSync(path.join(OUT, 'info.json'), JSON.stringify(info, null, 1));
  console.log(JSON.stringify(info, null, 1));
  await b.close(); server.close();
});
