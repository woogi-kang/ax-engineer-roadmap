// 눌러 보기 (177): which cookie passes which check. Runs inside the slide player as function(sec, api).
// gen.py puts COOKIES and GOT above this file. GOT comes from running auth.mjs (tools/lab.mjs), so nothing is computed here.
const $ = id => sec.querySelector('#' + id);
const WHY = {
  none: { same: '이름이 a이니 a라고 믿어요.', name: '이름이 b이니 b라고 믿어요. 누가 고쳤는지 묻지 않았어요.', late: '기한은 보지도 않아요.', cut: '서명이 없는 것도 몰라요.', old: '기한이 지난 것도 몰라요.' },
  sign: { same: '다시 계산한 서명과 같아요.', name: 'b로 다시 계산한 서명은 a의 서명과 달라요.', late: '서명은 기한까지 묶어서 계산해요. 기한을 고쳐도 어긋나요.', cut: '견줄 서명이 없어요.', old: '서명은 진짜라서 통과해요. 기한을 안 보면 언제까지나 통해요.' },
  both: { same: '서명도 맞고 기한도 남았어요.', name: 'b로 다시 계산한 서명은 a의 서명과 달라요.', late: '서명은 기한까지 묶어서 계산해요. 기한을 고쳐도 어긋나요.', cut: '견줄 서명이 없어요.', old: '서명은 맞지만 기한이 지났어요.' }
};
let c = 'name', k = 'none';
function draw() {
  for (const [id, v] of [['pl-c', c], ['pl-k', k]]) for (const b of $(id).querySelectorAll('button')) { b.classList.toggle('on', b.dataset.v === v); b.setAttribute('aria-pressed', b.dataset.v === v); }
  const [parts, bad] = COOKIES[c];
  $('pl-tok').innerHTML = parts.map((t, i) => {
    const col = i === bad ? '#A33131' : ['#2459C9', '#B26A00', '#5A3BB8'][i];
    return `<div style="height:150px;min-width:${[220, 440, 600][i]}px;border-radius:16px;border:3px ${t ? 'solid' : 'dashed'} ${col};display:flex;align-items:center;justify-content:center;font-size:52px;font-weight:700;color:${col};white-space:nowrap">${t || '지웠어요'}</div>`;
  }).join('<div style="font-size:72px;font-weight:900;color:#6A7180">.</div>');
  const who = GOT[k][c];
  const fooled = who && (c === 'name' || c === 'late' || c === 'cut' || c === 'old');
  $('pl-say').textContent = who ? `${who}로 통과해요` : '막혔어요 (401)';
  $('pl-say').style.color = who ? (fooled ? '#A33131' : '#1F8A4C') : (c === 'same' ? '#A33131' : '#1F8A4C');
  $('pl-why').textContent = WHY[k][c];
}
$('pl-c').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { c = b.dataset.v; draw(); } });
$('pl-k').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { k = b.dataset.v; draw(); } });
return { enter() { c = 'name'; k = 'none'; draw(); } };
