// 눌러 보기 (176): which test values reveal which bug. Runs inside the slide player as function(sec, api).
// gen.py puts VALS, WANT and GOT above this file. GOT comes from running the three functions, so nothing is computed here.
const $ = id => sec.querySelector('#' + id);
const SAY = {
  miss: ['버그가 있는데 모두 통과해요', '이 버그 때문에 결과가 달라지는 값이 아직 없어요.', '#A33131'],
  hit: ['버그를 찾았어요', '실패한 줄의 실제 값과 기대한 값을 비교해요.', '#1F8A4C'],
  ok: ['고른 값은 모두 맞아요', '고르지 않은 값은 확인하지 않았어요.', '#1D2330'],
  none: ['고른 값이 없어요', '값이 없으면 확인한 것도 없어요.', '#6A7180']
};
let bug = 'gt', on = new Set([0, 4]);
function draw() {
  for (const b of $('pl-bug').querySelectorAll('button')) { b.classList.toggle('on', b.dataset.v === bug); b.setAttribute('aria-pressed', b.dataset.v === bug); }
  for (const b of $('pl-val').querySelectorAll('button')) { b.classList.toggle('on', on.has(+b.dataset.v)); b.setAttribute('aria-pressed', on.has(+b.dataset.v)); }
  const pick = VALS.map((v, i) => i).filter(i => on.has(i));
  const bad = pick.filter(i => GOT[bug][i] !== WANT[i]);
  const cell = (x, w, t, c, s = 30) => `<p style="position:absolute;left:${x}px;top:0;width:${w}px;font-family:'JetBrains Mono','Noto Sans KR',monospace;font-size:${s}px;font-weight:700;line-height:64px;color:${c}">${t}</p>`;
  const row = (y, html, bg = 'transparent') => `<div style="position:absolute;left:0;top:${y}px;width:900px;height:64px;border-top:2px solid #DCD8CE;background:${bg}">${html}</div>`;
  $('pl-tab').innerHTML = row(0, cell(16, 220, '넣은 값', '#6A7180', 24) + cell(250, 220, '실제 값', '#6A7180', 24) + cell(490, 220, '기대한 값', '#6A7180', 24) + cell(730, 160, '결과', '#6A7180', 24))
    + pick.map((i, k) => {
      const f = bad.includes(i);
      return row(64 * (k + 1), cell(16, 220, VALS[i], '#1D2330') + cell(250, 220, GOT[bug][i], f ? '#A33131' : '#1D2330') + cell(490, 220, WANT[i], '#1D2330') + cell(730, 160, f ? 'F 실패' : '. 통과', f ? '#A33131' : '#1F8A4C'), f ? 'rgba(163,49,49,.08)' : 'transparent');
    }).join('');
  const box = $('pl-term');
  while (box.children.length > 1) box.lastChild.remove();
  const line = (t, c) => box.insertAdjacentHTML('beforeend', `<p style="height:45px;font-size:30px;line-height:45px;white-space:pre;color:${c}">${t}</p>`);
  line('<span style="color:#8FB3FF">~/shop-report $</span> uv run pytest -q', '#F2C46D');
  if (pick.length) line(pick.map(i => bad.includes(i) ? '<span style="color:#FF9C94">F</span>' : '<span style="color:#7FD18B">.</span>').join(''), '#D8DEE9');
  const ok = pick.length - bad.length;
  line(!pick.length ? 'no tests ran' : bad.length ? `${bad.length} failed${ok ? `, ${ok} passed` : ''}` : `${ok} passed`, !pick.length ? '#F2C46D' : bad.length ? '#FF9C94' : '#7FD18B');
  const [a, b, c] = SAY[!pick.length ? 'none' : bad.length ? 'hit' : bug === 'ok' ? 'ok' : 'miss'];
  $('pl-say').innerHTML = `<span style="color:${c}">${a}</span><br><span style="font-size:30px;color:#4A5262">${b}</span>`;
}
$('pl-bug').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { bug = b.dataset.v; draw(); } });
$('pl-val').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { const i = +b.dataset.v; on.has(i) ? on.delete(i) : on.add(i); draw(); } });
return { enter() { bug = 'gt'; on = new Set([0, 4]); draw(); } };
