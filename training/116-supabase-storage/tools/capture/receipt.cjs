// 영수증 그림을 Chromium으로 그려 PNG로 저장해요.
const { chromium } = require("/home/claude/ax-engineer-roadmap/training/site/node_modules/playwright");
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 300, height: 400 }, deviceScaleFactor: 2 });
  await p.setContent(`<body style="margin:0;font-family:sans-serif;background:#fff;color:#222;padding:24px">
  <h2 style="margin:0 0 18px">우리 카페 영수증</h2>
  <p style="display:flex;justify-content:space-between;margin:8px 0">아메리카노 2잔<span>9,000원</span></p>
  <p style="display:flex;justify-content:space-between;margin:8px 0">모카 1잔<span>5,500원</span></p>
  <hr><p style="display:flex;justify-content:space-between;font-weight:bold;font-size:20px">합계<span>14,500원</span></p></body>`);
  await p.screenshot({ path: process.argv[2] });
  await b.close();
})();
