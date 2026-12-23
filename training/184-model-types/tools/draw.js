// 합계가 틀리게 찍힌 영수증 그림을 그려요. 쓰는 법: NODE_PATH=../site/node_modules node tools/draw.js
const path = require('path');
const { chromium } = require('playwright');

const rows = [['아메리카노 2', '9,000'], ['치즈케이크 1', '6,500']];
const line = ([a, b], big) => `<div style="display:flex;justify-content:space-between;font-size:${big ? 28 : 22}px;margin:${big ? 16 : 0}px 0 22px">${`<span>${a}</span><span>${b}</span>`}</div>`;
const html = `<body style="margin:0;background:#d9d1c7;font-family:'Apple SD Gothic Neo',sans-serif;color:#000">
<div style="position:absolute;left:50px;top:30px;width:321px;height:551px;padding:30px;background:#fff">
<div style="text-align:center;font-size:32px">우리 카페</div>
<div style="text-align:center;font-size:20px;margin:12px 0 34px">2026-12-19 14:20</div>
${rows.map((r) => line(r)).join('')}<div style="border-top:2px solid #000"></div>${line(['합계', '16,500원'], true)}</div></body>`;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 480, height: 640 } });
  await page.setContent(html);
  await page.screenshot({ path: path.join(__dirname, '../src/img/receipt_wrong.png') });
  await browser.close();
})();
