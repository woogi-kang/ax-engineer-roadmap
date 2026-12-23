// 눌러 보기 (179): move the cut on 500 real probabilities. Runs inside the slide player as function(sec, api).
// gen.py puts SX, SW, PMAX and COL above this file. Every dot carries its probability (data-p) and whether it was a no-show (data-a).
const $ = id => sec.querySelector('#' + id);
const DOTS = [...sec.querySelectorAll('#dots circle')].map(c => ({ c, p: +c.dataset.p, a: +c.dataset.a }));
const range = $('lrange');
// 파이썬의 f"{값:.1%}"와 같은 반올림이에요. 딱 반이면 짝수 쪽으로 가요 (18/32 = 56.25%는 56.2%)
const pct = (a, b) => {
  if (!b) return '없음';
  const v = a / b * 1000, f = Math.floor(v), up = v - f > .5 || (v - f === .5 && f % 2 === 1);
  return ((up ? f + 1 : f) / 10).toFixed(1) + '%';
};
function draw() {
  const t = +range.value / 100, n = { tn: 0, fp: 0, fn: 0, tp: 0 };
  for (const d of DOTS) {
    const k = d.a ? (d.p >= t ? 'tp' : 'fn') : d.p >= t ? 'fp' : 'tn';
    n[k]++;
    d.c.setAttribute('fill', COL[k]);
  }
  for (const k in n) $('lm-' + k).firstElementChild.textContent = n[k];
  const x = SX + t / PMAX * SW;
  $('lcut').style.left = x - 2 + 'px';
  $('llab').style.left = x - 100 + 'px';
  $('llab').textContent = '기준 ' + t;
  $('lp').textContent = pct(n.tp, n.tp + n.fp);
  $('lpn').textContent = `알림 ${n.tp + n.fp}건 중 ${n.tp}건`;
  $('lr').textContent = pct(n.tp, n.tp + n.fn);
  $('lrn').textContent = `노쇼 ${n.tp + n.fn}건 중 ${n.tp}건`;
  $('la').textContent = pct(n.tp + n.tn, DOTS.length);
  range.setAttribute('aria-valuetext', `기준 ${t}, 정밀도 ${$('lp').textContent}, 재현율 ${$('lr').textContent}`);
  for (const b of $('lbtn').querySelectorAll('button')) { const on = +b.dataset.v === +range.value; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }
}
range.addEventListener('input', draw);
range.addEventListener('pointerup', () => range.blur()); // 끌고 난 뒤 방향키가 다시 쪽을 넘기게 해요
for (const t of ['touchstart', 'touchend']) range.addEventListener(t, e => e.stopPropagation()); // 끄는 동작을 쪽 넘기기로 세지 않아요
$('lbtn').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { range.value = b.dataset.v; draw(); } });
return { enter() { range.value = 50; draw(); } };
