// Prints the text the real Swagger UI shows for one open operation of an openapi.json. No browser: the bundle runs in jsdom.
// Usage: node swagger.cjs openapi.json <operationId>   (npm i swagger-ui-dist@5 jsdom, NODE_PATH=…/node_modules)
const { JSDOM } = require('jsdom');
const fs = require('fs');
const [, , file, op] = process.argv;
const w = new JSDOM('<!doctype html><div id="ui"></div>', { runScripts: 'outside-only', pretendToBeVisual: true, url: 'http://localhost/docs' }).window;
for (const k of ['fetch', 'Request', 'Response', 'Headers', 'TextEncoder', 'TextDecoder', 'structuredClone', 'AbortController', 'AbortSignal']) w[k] = globalThis[k];
w.scrollTo = () => {};
w.matchMedia = () => ({ matches: false, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {} });
w.eval(fs.readFileSync(require.resolve('swagger-ui-dist/swagger-ui-bundle.js'), 'utf8'));
w.SwaggerUIBundle({ spec: JSON.parse(fs.readFileSync(file)), domNode: w.document.getElementById('ui'), docExpansion: 'full', presets: [w.SwaggerUIBundle.presets.apis] });
const text = (sel, root) => [...root.querySelectorAll(sel)].map((e) => e.textContent.trim());
const t0 = Date.now();
(function look() {
  const el = [...w.document.querySelectorAll('.opblock')].find((e) => e.id.endsWith('-' + op));
  if (!el || !el.querySelector('.responses-table .highlight-code, .responses-table .no-margin')) {
    if (Date.now() - t0 > 20000) { console.error('not drawn: ' + op); process.exit(1); }
    return setTimeout(look, 200);
  }
  const rows = [...el.querySelectorAll('tr.response')].map((r) => ({
    code: text('.response-col_status', r)[0], description: text('.response-col_description__inner', r)[0] ?? '', example: text('.highlight-code code', r)[0] ?? '' }));
  console.log(JSON.stringify({ swagger_ui: require('swagger-ui-dist/package.json').version, summary: text('.opblock-summary-description', el)[0],
    description: text('.opblock-description', el)[0] ?? '', body: text('.body-param__example, .opblock-section-request-body .highlight-code code', el)[0] ?? '', responses: rows }));
  process.exit(0);
})();
