// README 첫 그림을 그려요. 실행: NODE_PATH=../../site/node_modules node tools/draw.js
// 서비스 이름은 1단계에서 직접 적을 답이라 그림에는 빈칸으로 둬요.
const { chromium } = require('playwright');
const path = require('path');
const F = 'font-family="Pretendard, Noto Sans KR, sans-serif"';
const C = { blue: ['#EFF6FF', '#2563EB'], gray: ['#F7F8FA', '#D1D5DB'], green: ['#ECFDF5', '#047857'], amber: ['#FFFBEB', '#B45309'] };
const tx = (x, y, s, o = {}) => `<text x="${x}" y="${y}" text-anchor="${o.a ?? 'middle'}" font-size="${o.s ?? 15}" font-weight="${o.w ?? 400}" fill="${o.c ?? '#334155'}" ${F}>${s}</text>`;
const rect = (x, y, w, h, c) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="12" fill="${C[c][0]}" stroke="${C[c][1]}" stroke-width="1.2"/>`;
const blank = (x, y, w, t) => tx(x, y + 18, t, { a: 'start', s: 13.5, w: 700, c: '#64748B' }) + `<rect x="${x + 38}" y="${y}" width="${w - 38}" height="26" rx="6" fill="#fff" stroke="#94A3B8" stroke-width="1.2" stroke-dasharray="5 4"/>`;
const spot = (x, y, w, c, n, t, s) => rect(x, y, w, 138, c) + tx(x + 16, y + 30, `${n}. ${t}`, { a: 'start', s: 17, w: 700, c: '#0F172A' }) + tx(x + 16, y + 54, s, { a: 'start', s: 14 })
  + blank(x + 16, y + 68, w - 32, 'AWS') + blank(x + 16, y + 100, w - 32, 'GCP');
const line = (d, col) => `<path d="${d}" fill="none" stroke="${col}" stroke-width="2" marker-end="url(#m${col.slice(1)})"/>`;
const mark = (col) => `<marker id="m${col.slice(1)}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="${col}"/></marker>`;
const B = '#2563EB', A = '#B45309';
const body = rect(24, 20, 592, 52, 'gray') + tx(320, 52, '손님: 모집 글을 보고 신청하고, 궁금한 것을 물어요', { s: 16, w: 700, c: '#0F172A' })
  + line('M164 72V120', B) + tx(176, 102, '신청', { a: 'start', w: 700, c: B }) + line('M476 72V120', A) + tx(488, 102, '질문', { a: 'start', w: 700, c: A })
  + spot(24, 124, 280, 'blue', 1, '신청 API', '컨테이너로 켜요') + spot(336, 124, 280, 'amber', 2, '답하는 에이전트', '도는 자리예요')
  + line('M80 262V310', B) + line('M164 262V286H320V310', B) + line('M248 262V274H540V310', B)
  + spot(24, 314, 188, 'gray', 3, '파일 보관', '포스터와 첨부') + spot(226, 314, 188, 'gray', 4, '신청자 명단', 'PostgreSQL') + spot(428, 314, 188, 'gray', 5, '비밀 금고', 'DB 비밀번호')
  + spot(24, 500, 592, 'green', 6, '질문에 답하는 모델', '이름과 연락처는 보내지 않아요');
// 에이전트에서 모델로 가는 선은 오른쪽 바깥으로 돌려요
const route = line('M616 193H630V569H620', A);
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="640" height="658" viewBox="0 0 640 658"><defs>${[B, A].map(mark).join('')}</defs><rect width="640" height="658" fill="#fff"/>${body}${route}</svg>`;
(async () => {
  const b = await chromium.launch(); const page = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 640, height: 658 } });
  await page.setContent(`<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700&display=swap"><style>body{margin:0}svg{display:block}</style>${svg}`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(path.resolve(__dirname, '..'), 'img', 'recruit-cloud-architecture.png') });
  await b.close();
})();
