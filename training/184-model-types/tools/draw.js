// 수업에 쓰는 영수증 그림 세 장을 그려요. receipt_wrong.png는 합계가 1,000원 틀리게 찍힌 영수증이에요.
// 쓰는 법: NODE_PATH=../site/node_modules node tools/draw.js
const path = require('path');
const { chromium } = require('playwright');

const receipts = {
  receipt_shop: { rows: [['스프링노트 2', '9,000'], ['볼펜 1', '5,000']], total: '14,000원' },
  receipt_refund: { rows: [['점토 200g 1', '15,000']], total: '15,000원', stamp: '환불 완료' },
  receipt_wrong: { date: '2026-12-19 14:20', rows: [['스프링노트 2', '9,000'], ['스탬프 1', '6,500']], total: '16,500원' },
};
const line = ([a, b], big) => `<div style="display:flex;justify-content:space-between;font-size:${big ? 28 : 22}px;margin:${big ? 16 : 0}px 0 22px">${`<span>${a}</span><span>${b}</span>`}</div>`;
const html = ({ date, rows, total, stamp }) => `<body style="margin:0;background:#d9d1c7;font-family:'Apple SD Gothic Neo',sans-serif;color:#000">
<div style="position:absolute;left:50px;top:30px;width:321px;height:521px;padding:30px;background:#fff">
<div style="text-align:center;font-size:32px;margin-bottom:${date ? 12 : 54}px">우리 문구</div>
${date ? `<div style="text-align:center;font-size:20px;margin-bottom:34px">${date}</div>` : ''}
${rows.map((r) => line(r)).join('')}<div style="border-top:2px solid #000"></div>${line(['합계', total], true)}
${stamp ? `<div style="position:absolute;left:0;right:0;bottom:50px;text-align:center;font-size:40px;color:#f00">${stamp}</div>` : ''}</div></body>`;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 480, height: 640 } });
  for (const [name, receipt] of Object.entries(receipts)) {
    await page.setContent(html(receipt));
    await page.screenshot({ path: path.join(__dirname, `../src/img/${name}.png`) });
  }
  await browser.close();
})();
