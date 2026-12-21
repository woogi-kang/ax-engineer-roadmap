const { chromium } = require('playwright');
const fs = require('fs');
const B = 'http://localhost:5199/';
(async () => {
  const br = await chromium.launch();
  const res = {};
  async function run(name, q, steps) {
    const ctx = await br.newContext({ viewport: { width: 560, height: 360 }, deviceScaleFactor: 2, locale: 'ko-KR' });
    const pg = await ctx.newPage();
    const logs = [];
    pg.on('console', async m => { const e = { type: m.type(), text: m.text(), t: Date.now() }; logs.push(e); try { const a = await Promise.all(m.args().map(x => x.jsonValue().catch(() => '?'))); let f = String(a[0]); let i = 1; f = f.replace(/%[sdoOc]/g, () => { const v = a[i++]; return typeof v === 'string' ? v : JSON.stringify(v); }); e.fmt = [f, ...a.slice(i).map(v => typeof v === 'string' ? v : JSON.stringify(v))].join(' '); } catch (err) {} });
    pg.on('pageerror', e => logs.push({ type: 'pageerror', text: String(e.message) }));
    await pg.addInitScript(() => {
      window.__muts = [];
      new MutationObserver(ms => { for (const m of ms) window.__muts.push({ type: m.type, target: m.target.nodeName, old: m.oldValue, val: m.type === 'characterData' ? m.target.data : null, added: [...m.addedNodes].map(n => n.nodeName), removed: [...m.removedNodes].map(n => n.nodeName) }); })
        .observe(document, { subtree: true, childList: true, characterData: true, characterDataOldValue: true, attributes: true, attributeOldValue: true });
    });
    await pg.goto(B + '?d=' + name + (q || ''));
    await pg.waitForTimeout(800);
    let first = true;
    const out = { steps: [] };
    for (const s of steps) {
      const before = first ? 0 : logs.length; first = false;
      await pg.evaluate(() => { window.__muts = []; });
      await s.do(pg);
      await pg.waitForTimeout(s.wait || 600);
      const st = { label: s.label, logs: logs.slice(before), muts: await pg.evaluate(() => window.__muts), html: await pg.evaluate(() => document.getElementById('root').innerHTML), title: await pg.title() };
      if (s.shot) { await pg.screenshot({ path: `/tmp/ri/out/shots/${s.shot}.png` }); st.shot = s.shot; }
      if (s.vals) st.vals = await pg.evaluate(() => [...document.querySelectorAll('input:not([type=checkbox])')].map(i => i.value));
      out.steps.push(st);
    }
    out.initial = logs.slice(0, 0);
    res[name + (q || '')] = out;
    await ctx.close();
  }
  const nop = { label: 'load', do: async () => {} };
  await run('counter', '', [{ ...nop }, { label: 'click', do: p => p.click('button') }]);
  await run('batch', '', [{ ...nop }, { label: 'value', do: p => p.click('#v') }, { label: 'fn', do: p => p.click('#f') }]);
  await run('later', '', [{ ...nop }, { label: 'click3', do: async p => { await p.click('button'); await p.click('button'); await p.click('button'); }, wait: 2600 }]);
  await run('commit', '', [{ ...nop }, { label: 'click', do: p => p.click('button') }]);
  await run('type', '', [{ label: 'typed', do: async p => { await p.fill('#memo', '샷 추가'); await p.fill('#memo2', '샷 추가'); }, shot: 'type-1', vals: 1 }, { label: 'toggle', do: p => p.check('input[type=checkbox]'), shot: 'type-2', vals: 1 }]);
  for (const k of ['index', 'id']) await run('keys', '&key=' + k, [{ label: 'typed', do: p => p.locator('p input').first().fill('얼음 적게'), shot: 'keys-' + k + '-1', vals: 1 }, { label: 'add', do: p => p.click('button'), shot: 'keys-' + k + '-2', vals: 1 }]);
  await run('hooks', '', [{ ...nop }, { label: 'click', do: p => p.click('button'), wait: 1000 }]);
  await run('effect', '', [{ ...nop }, { label: 'click', do: p => p.click('button') }]);
  await run('effect', '&strict=1', [{ ...nop }]);
  await run('counter', '&strict=1', [{ ...nop }]);
  await run('toomany', '', [{ ...nop, wait: 1000 }]);
  await run('push', '', [{ ...nop }, { label: 'push', do: p => p.click('#push') }, { label: 'new', do: p => p.click('#new') }]);
  await run('loop', '', [{ ...nop, wait: 1500 }]);
  fs.writeFileSync('/tmp/ri/out/res.json', JSON.stringify(res, null, 1));
  await br.close();
})();
