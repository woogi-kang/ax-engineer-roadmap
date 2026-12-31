// Prometheus의 그래프 화면을 tools/out/shots에 찍어요. demo.py의 drill 다음에, 컨테이너가 켜져 있을 때 실행해요.
// Usage: node tools/shots.js 끝나는_시각(초)   (NODE_PATH에 playwright가 있어야 해요)
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
const out = path.join(__dirname, 'out', 'shots');
fs.mkdirSync(out, { recursive: true });
const ratio = '100 * sum(rate(shop_requests_total{path="/orders", result="5xx"}[1m])) / sum(rate(shop_requests_total{path="/orders"}[1m]))';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 780, height: 900 }, deviceScaleFactor: 2.4, timezoneId: 'Asia/Seoul', locale: 'ko-KR' });
  const q = new URLSearchParams({ 'g0.expr': ratio, 'g0.show_tree': '0', 'g0.tab': 'graph', 'g0.range_input': '5m', 'g0.res_type': 'fixed', 'g0.res_step': '5' });
  if (process.argv[2]) { q.set('g0.end_input', new Date(+process.argv[2] * 1000).toISOString().slice(0, 19).replace('T', ' ')); }
  await p.goto('http://localhost:19390/query?' + q);
  await p.waitForTimeout(3000);
  await p.screenshot({ path: path.join(out, 'graph.png'), clip: { x: 16, y: 340, width: 748, height: 550 } });
  await b.close();
})();
