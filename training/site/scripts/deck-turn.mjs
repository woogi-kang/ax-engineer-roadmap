// 슬라이드를 쪽 단위로 넘기면(화살표 버튼, 사이트의 다음 버튼, 쪽 번호, 목차) 넘어간 장이 완성된 화면으로 열리게 해요.
// 지금 방식은 tools/build_player.js에 있어요. 그 전에 만든 덱은 사이트에 복사할 때 같은 코드로 바꿔요.
// 덱 HTML을 고치면 PDF(v2/<HTML 해시>)를 모두 다시 만들어야 해서, 원본은 다음에 덱을 다시 만들 때 저절로 맞춰지게 둬요.
/** [예전 코드, 지금 코드] */
export const TURNS = [
  ["function show(n,dir){", "function show(n,dir,done){"],
  ["const target=(!animOn||dir<0)?steps[n].length:seen[n];", "const target=(!animOn||dir<0||done)?steps[n].length:seen[n];"],
  ["function nextPage(){show(cur+1,1);}", "function nextPage(){show(cur+1,1,true);}"],
  ["if(n!==cur)show(n,n<cur?-1:1);}", "if(n!==cur)show(n,n<cur?-1:1,true);}"],
  ["cur=start;step=animOn?0:steps[cur].length;", "cur=start;step=animOn&&!cur?0:steps[cur].length;"],
  [
    "남은 애니메이션을 건너뛰고 바로 넘겨요.<br>",
    "남은 애니메이션을 건너뛰고 바로 넘겨요. 넘어간 장은 완성된 화면으로 열리고, <kbd>R</kbd>을 누르면 처음부터 다시 볼 수 있어요.<br>",
  ],
];

export function turnDeck(html, name = "덱") {
  for (const [before, after] of TURNS) {
    if (html.includes(after)) continue;
    const at = html.indexOf(before);
    if (at < 0 || html.indexOf(before, at + 1) >= 0) throw new Error(`${name}: 쪽 넘기기 코드를 찾지 못했어요. tools/build_player.js와 scripts/deck-turn.mjs를 맞춰요.\n  ${before}`);
    html = html.replace(before, () => after);
  }
  return html;
}
