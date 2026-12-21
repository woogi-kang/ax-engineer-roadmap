// Opens the chapter's example pages in Chromium the way Live Preview serves them (http://127.0.0.1:3000/...)
// and saves what the deck shows: screenshots of each CSS stage and mistake, element boxes, hover frames,
// the matched rules F12's Styles pane shows (read with the DevTools protocol) and pixel comparisons.
// Usage (in the chapter folder): node tools/shots.js tools/out   (needs python3 for the little web server)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const out = process.argv[2] || 'tools/out';
fs.mkdirSync(out, { recursive: true });
const ROOT = path.resolve(__dirname, '..');
const stage = n => fs.readFileSync(path.join(ROOT, 'tools/stages', n + '.css'), 'utf8');
const END = stage('s4');
function rep(s, a, b) { if (!s.includes(a)) throw new Error('not found: ' + a); return s.split(a).join(b); }

// every variant is the finished file (or a stage) with one change, so a slide changes one thing
const V = {
  s0: stage('s0'), s1: stage('s1'), s2: stage('s2'), s3: stage('s3'), s4: END,
  // 60's h1 size edited: 64 wrote h1 again further down, so nothing changes
  's0-h1': rep(stage('s0'), 'h1 {\n  color: #2459c9;\n  font-size: 44px;', 'h1 {\n  color: #2459c9;\n  font-size: 64px;'),
  // smallest example: one value in :root
  's2-green': rep(stage('s2'), '--main: #2459c9;', '--main: #1f8a4c;'),
  green: rep(rep(END, '--main: #2459c9;', '--main: #1f8a4c;'), '--band: #e5ecfa;', '--band: #e6f4ec;'),
  'e-typo': rep(END, 'background-color: var(--band);', 'background-color: var(--bnad);'),
  'e-novar': rep(END, 'background-color: var(--band);', 'background-color: --band;'),
  'e-scope': rep(rep(END, '  --dark: #3f5873;\n', ''), 'header {\n  grid-area: header;\n', 'header {\n  --dark: #3f5873;\n  grid-area: header;\n'),
  'e-space': rep(END, 'nav a:hover {', 'nav a :hover {'),
  // table borders without border-collapse: every cell draws its own border
  'table-double': rep(END, 'table {\n  border-collapse: collapse;\n}\n', ''),
  // transition taken out: the color jumps
  notrans: rep(END, '  transition: background-color 0.2s;\n', ''),
  // transition written only in :hover: smooth going in, a jump coming out
  'e-trans': rep(rep(END, '  transition: background-color 0.2s;\n', ''), 'nav a:hover {\n', 'nav a:hover {\n  transition: background-color 0.2s;\n'),
  nest: rep(END, `nav a {
  display: block;
  padding: 4px 14px;
  border-radius: 8px;
  color: var(--main);
  text-decoration: none;
  transition: background-color 0.2s;
}
nav a:hover {
  background-color: var(--main);
  color: #ffffff;
}`, `nav {
  a {
    display: block;
    padding: 4px 14px;
    border-radius: 8px;
    color: var(--main);
    text-decoration: none;
    transition: background-color 0.2s;

    &:hover {
      background-color: var(--main);
      color: #ffffff;
    }
  }
}`),
};
{ // @media blocks moved to the top of the file: the plain rules below win
  const i = END.indexOf('/* 6. 화면 폭');
  V['e-order'] = END.slice(i) + '\n' + END.slice(0, i).replace(/\n+$/, '\n');
}
fs.mkdirSync(path.join(ROOT, 'tools/samples'), { recursive: true });
for (const k of ['table-double', 'notrans', 'e-trans', 's0-h1', 's2-green', 'green', 'e-typo', 'e-novar', 'e-scope', 'e-space', 'nest', 'e-order'])
  fs.writeFileSync(path.join(ROOT, 'tools/samples', k + '.css'), V[k]);

(async () => {
  const srv = spawn('python3', ['-m', 'http.server', '3000', '--bind', '127.0.0.1', '-d', ROOT], { stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 1200));
  const browser = await chromium.launch();
  const log = {};
  const boxes = {};
  const SEL = { header: 'body > header', nav: 'nav', navA: 'nav a', h1: 'h1', main: 'main', intro: '.intro', cards: '.cards', article: '.cards article', aside: 'body > aside', footer: 'body > footer', table: 'table', contact: '#contact', h2: 'h2', menu: '.menu-list', pick: '.pick', sec2: 'main section:nth-of-type(2)', sec1: 'main section:nth-of-type(1)' };

  async function open(w, page, css) {
    const p = await browser.newPage({ viewport: { width: w, height: 800 }, deviceScaleFactor: 2, locale: 'ko-KR' });
    if (css) await p.route('**/style.css', r => r.fulfill({ contentType: 'text/css', body: V[css] }));
    // the DevTools protocol has to watch the page before it loads, or it loses the line numbers of the rules
    p.__cdp = await p.context().newCDPSession(p);
    await p.__cdp.send('DOM.enable'); await p.__cdp.send('CSS.enable');
    await p.goto('http://127.0.0.1:3000/examples/' + page + '/index.html');
    await p.evaluate(() => document.fonts.ready);
    return p;
  }
  async function shot(name, w, page, css, hover) {
    const p = await open(w, page, css);
    if (hover) { await p.hover(hover); await p.waitForTimeout(500); }
    await p.screenshot({ path: path.join(out, name + '.png'), fullPage: true });
    const b = { size: await p.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.scrollHeight]) };
    for (const [k, s] of Object.entries(SEL))
      b[k] = await p.$$eval(s, els => els.map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y + scrollY, r.width, r.height].map(v => Math.round(v * 10) / 10); }));
    boxes[name] = b;
    return p;
  }
  async function cssOf(p, sel, props) {
    return p.$eval(sel, (e, props) => { const c = getComputedStyle(e); return Object.fromEntries(props.map(k => [k, c[k]])); }, props);
  }
  // F12 Styles pane: the rules that match one element, in the order the pane lists them (latest first)
  async function matched(p, sel) {
    const s = p.__cdp;
    const { root } = await s.send('DOM.getDocument');
    const { nodeId } = await s.send('DOM.querySelector', { nodeId: root.nodeId, selector: sel });
    const m = await s.send('CSS.getMatchedStylesForNode', { nodeId });
    const rules = m.matchedCSSRules.filter(r => r.rule.origin === 'regular').map(r => ({
      selector: r.rule.selectorList.text,
      line: r.rule.style.range ? r.rule.style.range.startLine : null,
      media: (r.rule.media || []).map(x => x.text),
      props: r.rule.style.cssProperties.filter(x => x.range).map(x => ({ name: x.name, value: x.value, parsedOk: x.parsedOk !== false })),
    }));
    // cascade by hand (same specificity order the pane uses): the last valid declaration of a name wins
    const seen = {};
    for (let i = rules.length - 1; i >= 0; i--) for (const pr of [...rules[i].props].reverse()) {
      if (!pr.parsedOk) { pr.state = 'invalid'; continue; }
      if (seen[pr.name]) pr.state = 'overridden'; else { pr.state = 'used'; seen[pr.name] = 1; }
    }
    return rules.reverse();
  }

  let p;
  p = await shot('s0', 1100, 'profile', 's0'); log.s0h1 = await matched(p, 'h1'); log.s0h1CS = await cssOf(p, 'h1', ['fontSize', 'color']); await p.close();
  p = await shot('s0-h1', 1100, 'profile', 's0-h1'); await p.close();
  for (const s of ['s1', 's2', 's3']) { p = await shot(s, 1100, 'profile', s); await p.close(); }
  p = await shot('s2-green', 1100, 'profile', 's2-green'); await p.close();
  p = await shot('end', 1100, 'profile', 's4'); log.endRoot = await p.evaluate(() => { const c = getComputedStyle(document.documentElement); return ['--main', '--band', '--gap'].map(k => [k, c.getPropertyValue(k)]); }); log.endGap1100 = await cssOf(p, 'body', ['rowGap']); log.navA = await matched(p, 'nav a'); await p.close();
  p = await shot('end-390', 390, 'profile', 's4'); log.endGap390 = await cssOf(p, 'body', ['rowGap']); await p.close();
  p = await shot('green', 1100, 'profile', 'green'); await p.close();
  p = await shot('hover-nav', 1100, 'profile', 's4', 'nav li:nth-child(2) a'); log.hoverNav = await cssOf(p, 'nav li:nth-child(2) a', ['backgroundColor', 'color']); await p.close();
  p = await shot('hover-card', 1100, 'profile', 's4', '.cards article:nth-child(2)'); log.hoverCard = await cssOf(p, '.cards article:nth-child(2)', ['borderTopColor']); await p.close();
  p = await shot('e-space', 1100, 'profile', 'e-space', 'nav li:nth-child(2) a'); log.eSpace = await cssOf(p, 'nav li:nth-child(2) a', ['backgroundColor', 'color']); await p.close();
  p = await shot('e-typo', 1100, 'profile', 'e-typo'); log.eTypo = await cssOf(p, 'header', ['backgroundColor']); log.eTypoRules = await matched(p, 'header'); await p.close();
  p = await shot('e-novar', 1100, 'profile', 'e-novar'); log.eNovar = await cssOf(p, 'header', ['backgroundColor']); log.eNovarRules = await matched(p, 'header'); await p.close();
  p = await shot('e-scope', 1100, 'profile', 'e-scope'); log.eScope = await cssOf(p, 'body > footer', ['backgroundColor']); log.eScopeHeader = await p.evaluate(() => getComputedStyle(document.querySelector('header')).getPropertyValue('--dark')); await p.close();
  p = await shot('e-order', 1100, 'profile', 'e-order'); log.eOrder = await cssOf(p, '.cards', ['gridTemplateColumns']); log.eOrderRules = await matched(p, '.cards'); await p.close();
  p = await shot('table-double', 1100, 'profile', 'table-double'); await p.close();
  p = await shot('nest', 1100, 'profile', 'nest'); await p.close();
  p = await shot('nest-hover', 1100, 'profile', 'nest', 'nav li:nth-child(2) a'); await p.close();
  p = await shot('cafe', 1100, 'cafe-site'); await p.close();
  p = await shot('cafe-390', 390, 'cafe-site'); await p.close();
  p = await shot('cafe-hover', 1100, 'cafe-site', null, '.menu-list article:nth-child(2)'); await p.close();

  // transition: background of the hovered link sampled every frame for 400 ms (0.2s by the rule), going in and coming out
  for (const [name, css] of [['trans', 's4'], ['notrans', 'notrans'], ['etrans', 'e-trans']]) {
    p = await open(1100, 'profile', css);
    const a = 'nav li:nth-child(2) a';
    const sample = () => p.evaluate(sel => new Promise(res => { const s = []; const el = document.querySelector(sel); const t0 = performance.now(); (function f() { const t = performance.now() - t0; s.push([Math.round(t), getComputedStyle(el).backgroundColor]); if (t < 400) requestAnimationFrame(f); else res(s); })(); }), a);
    await p.mouse.move(5, 700);
    const sin = sample(); await p.hover(a); const vin = await sin;
    await p.waitForTimeout(300);
    const sout = sample(); await p.mouse.move(5, 700); const vout = await sout;
    log[name] = { in: vin, out: vout };
    await p.close();
  }
  // pixel comparisons are done in python (tools/compare.py) from the PNGs
  fs.writeFileSync(path.join(out, 'boxes.json'), JSON.stringify(boxes, null, 1));
  fs.writeFileSync(path.join(out, 'shots.json'), JSON.stringify(log, null, 1));
  await browser.close();
  srv.kill();
  console.log('saved to', out);
})();
