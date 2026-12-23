// README 그림 3장을 그려요. 실행: NODE_PATH=../../site/node_modules node tools/draw.js
// 숫자는 solution을 실제로 돌린 값이에요(recorded.json).
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const ROOT = path.resolve(__dirname, '..');
const F = 'font-family="Pretendard, Noto Sans KR, sans-serif"';
const M = 'font-family="JetBrains Mono, monospace"';
const C = { blue: ['#EFF6FF', '#2563EB'], gray: ['#F7F8FA', '#D1D5DB'], green: ['#ECFDF5', '#047857'], amber: ['#FFFBEB', '#B45309'] };
const box = (x, y, w, h, c, t, subs = [], mono = false) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="12" fill="${C[c][0]}" stroke="${C[c][1]}" stroke-width="1.2"/>`
  + `<text x="${x + w / 2}" y="${y + h / 2 - subs.length * 10.5 + 6}" text-anchor="middle" font-size="17" font-weight="700" fill="#0F172A" ${mono ? M : F}>${t}</text>`
  + subs.map((s, i) => `<text x="${x + w / 2}" y="${y + h / 2 - subs.length * 10.5 + 29 + i * 21}" text-anchor="middle" font-size="14.5" fill="#334155" ${F}>${s}</text>`).join('');
const line = (d, col) => `<path d="${d}" fill="none" stroke="${col}" stroke-width="2" marker-end="url(#m${col.slice(1)})"/>`;
const mark = (col) => `<marker id="m${col.slice(1)}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="${col}"/></marker>`;
const tx = (x, y, s, o = {}) => `<text x="${x}" y="${y}" text-anchor="${o.a ?? 'middle'}" font-size="${o.s ?? 15}" font-weight="${o.w ?? 400}" fill="${o.c ?? '#334155'}" ${F}>${s}</text>`;
const svg = (w, h, b) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><defs>${['#2563EB', '#047857', '#B45309'].map(mark).join('')}</defs><rect width="${w}" height="${h}" fill="#fff"/>${b}</svg>`;

const pipeline = svg(640, 500,
  box(24, 24, 280, 84, 'gray', '문의 20개', ['data/inbox.csv의 채점용']) + box(336, 24, 280, 84, 'gray', '상자 사진 6장', ['data/photos'])
  + line('M164 108V146', '#2563EB') + line('M476 108V146', '#2563EB')
  + box(24, 150, 280, 84, 'blue', 'sort_inbox.py', ['분류와 확률'], true) + box(336, 150, 280, 84, 'blue', 'photos.py', ['찢어졌을 확률'], true)
  + line('M100 234V322', '#047857') + line('M228 234V262H400V322', '#B45309') + line('M540 234V322', '#B45309')
  + tx(112, 284, '0.9 이상', { a: 'start', w: 700, c: '#047857' }) + tx(314, 284, '0.9 미만', { w: 700, c: '#B45309' }) + tx(530, 284, '0.05와 0.9 사이', { w: 700, c: '#B45309', a: 'end' })
  + box(24, 326, 220, 150, 'green', '자동으로 나눠요', ['문의 7개, 틀린 것 0개', 'auto.csv']) + box(276, 326, 340, 150, 'amber', '직원이 봐요', ['문의 13개 (review.csv)', '사진 3장']));

const cuts = [['0.00', 20, 5], ['0.60', 18, 3], ['0.80', 16, 2], ['0.90', 13, 0], ['0.95', 10, 0]];
const cutimg = svg(640, 420, tx(24, 40, '연습용 20개를 기준마다 나눈 결과', { a: 'start', s: 18, w: 700, c: '#0F172A' })
  + cuts.map(([k, kept, wrong], i) => {
    const y = 74 + i * 56; const u = 21.5; const ok = kept - wrong;
    const seg = (x, n, f, s, t) => n ? `<rect x="${x}" y="${y}" width="${n * u - 3}" height="38" rx="6" fill="${f}" stroke="${s}" stroke-width="1.2"/>${tx(x + n * u / 2 - 1.5, y + 25, t, { w: 700, c: '#0F172A' })}` : '';
    const x0 = 160;
    return tx(24, y + 25, `기준 ${k}`, { a: 'start', w: k === '0.90' ? 700 : 400, s: 16, c: '#0F172A' })
      + seg(x0, ok, '#ECFDF5', '#047857', ok) + seg(x0 + ok * u, wrong, '#FEF2F2', '#DC2626', wrong) + seg(x0 + kept * u, 20 - kept, '#FFFBEB', '#B45309', 20 - kept);
  }).join('')
  + [['#ECFDF5', '#047857', '맡겨서 맞힘'], ['#FEF2F2', '#DC2626', '맡겼는데 틀림'], ['#FFFBEB', '#B45309', '직원에게']].map(([f, s, t], i) => `<rect x="${160 + i * 142}" y="372" width="18" height="18" rx="4" fill="${f}" stroke="${s}" stroke-width="1.2"/>${tx(184 + i * 142, 387, t, { a: 'start' })}`).join(''));

const ph = [['box1', '0.0013', '멀쩡함'], ['box2', '0.6168', '직원 확인'], ['box3', '0.0012', '멀쩡함'], ['box4', '0.1673', '직원 확인'], ['box5', '0.0016', '멀쩡함'], ['box6', '0.6279', '직원 확인']];
const b64 = (n) => 'data:image/png;base64,' + fs.readFileSync(path.join(ROOT, 'starter/data/photos', n + '.png')).toString('base64');
const photos = svg(640, 460, ph.map(([n, p, j], i) => {
  const x = 24 + (i % 3) * 202, y = 24 + Math.floor(i / 3) * 214; const c = j === '멀쩡함' ? '#047857' : '#B45309';
  return `<image x="${x}" y="${y}" width="188" height="141" href="${b64(n)}"/><rect x="${x}" y="${y}" width="188" height="141" fill="none" stroke="#D1D5DB"/>`
    + tx(x, y + 164, `${n}.png`, { a: 'start', s: 14 }) + tx(x + 188, y + 164, p, { a: 'end', s: 14, w: 700, c: '#0F172A' }) + tx(x, y + 188, j, { a: 'start', w: 700, c });
}).join(''));

(async () => {
  const b = await chromium.launch(); const page = await b.newPage({ deviceScaleFactor: 2 });
  for (const [name, s] of [['pipeline', pipeline], ['cut', cutimg], ['photos', photos]]) {
    const [, w, h] = s.match(/width="(\d+)" height="(\d+)"/);
    await page.setViewportSize({ width: +w, height: +h });
    await page.setContent(`<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700&family=JetBrains+Mono:wght@700&display=swap"><style>body{margin:0}svg{display:block}</style>${s}`, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(ROOT, 'img', `offline-inbox-${name}.png`) });
  }
  await b.close();
})();
