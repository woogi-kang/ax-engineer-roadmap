// 눌러 보기 (175): where the notice line goes (stdout or stderr) x what the command ends with (nothing, > file, | bars.py).
// Runs inside the slide player as function(sec, api). gen.py puts RUNS (six real runs from tools/out) above this file.
const $ = id => sec.querySelector('#' + id);
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const TO = { '': '화면', file: 'wed-report.txt 파일', pipe: 'bars.py' };
let way = 'out', end = 'pipe';

function chip(text, bad) {
  return `<p style="font-family:'JetBrains Mono','Noto Sans KR',monospace;font-size:22px;font-weight:700;line-height:44px;height:44px;padding:0 14px;border-radius:10px;white-space:nowrap;`
    + (bad ? 'background:#A33131;color:#FFFFFF' : 'background:#FFFFFF;color:#1D2330') + `">${esc(text)}</p>`;
}
function draw() {
  for (const [id, v] of [['pl-way', way], ['pl-end', end]])
    for (const b of $(id).querySelectorAll('button')) { b.classList.toggle('on', b.dataset.v === v); b.setAttribute('aria-pressed', b.dataset.v === v); }
  const out = [chip('매출 두 줄', false)], err = [];
  (way === 'out' ? out : err).unshift(chip('건너뜀: …', true));
  $('pl-ro').innerHTML = out.join('');
  $('pl-re').innerHTML = err.join('') || '<p style="font-size:24px;color:#6A7180;line-height:44px">나가는 내용이 없어요</p>';
  $('pl-tot').textContent = TO[end];
  const box = $('pl-term');
  while (box.children.length > 1) box.lastChild.remove();
  for (const t of RUNS[way + '|' + end]) {
    const cmd = t.startsWith('$ ');
    const red = /^(ValueError|건너뜀)/.test(t);
    box.insertAdjacentHTML('beforeend', `<p style="height:36px;font-size:24px;line-height:36px;white-space:pre;color:${cmd ? '#F2C46D' : red ? '#FF9C94' : '#D8DEE9'}">${cmd ? '<span style="color:#8FB3FF">~/shop-report $</span> ' + esc(t.slice(2)) : esc(t)}</p>`);
  }
}
$('pl-way').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { way = b.dataset.v; draw(); } });
$('pl-end').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { end = b.dataset.v; draw(); } });
return { enter() { way = 'out'; end = 'pipe'; draw(); } };
