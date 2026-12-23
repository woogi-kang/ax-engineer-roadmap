// 도해를 그리는 작은 도구. 좌표는 모두 px이고 왼쪽 위가 (0, 0)이에요.
/** 상자. 맨 앞의 <b>는 제목 줄, 나머지는 그 아래 설명이에요. */
export function node(x, y, w, h, html, cls = "") {
  const [, title = "", rest = ""] = html.match(/^(<b[ >][\s\S]*?<\/b>)?([\s\S]*)$/);
  return `<div class="n ${cls}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px">${title}${rest && `<span>${rest}</span>`}</div>`;
}
export const text = (x, y, w, html, cls = "") => `<div class="t ${cls}" style="left:${x}px;top:${y}px;width:${w}px">${html}</div>`;
export const group = (x, y, w, h, label, side = "left") => `<div class="g ${side}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px"><span>${label}</span></div>`;
export const label = (x, y, html, tone = "") => `<div class="l ${tone}" style="left:${x}px;top:${y}px">${html}</div>`;
export const card = (x, y, w, title, lists, cls = "") => `<div class="card ${cls}" style="left:${x}px;top:${y}px;width:${w}px"><b>${title}</b>${lists.map((rows) => `<ul>${rows.map((r) => (Array.isArray(r) ? `<li class="${r[2] ?? ""}">${r[0]}<em>${r[1]}</em></li>` : `<li>${r}</li>`)).join("")}</ul>`).join("")}</div>`;
export const shot = (x, y, w, h, src, bar) => `<div class="shot" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px">${bar ? `<span>${bar}</span>` : ""}<img src="${src}" alt=""></div>`;

const COLOR = { "": "var(--mute)", ac: "var(--ac)", ok: "var(--ok)", err: "var(--err)", warn: "var(--warn)" };
/** 화살표. points는 [x, y] 목록, tone은 색, dash는 점선, both는 양쪽 머리, none은 머리 없음 */
export function arrow(points, { tone = "", dash = false, both = false, none = false, curve } = {}) {
  const d = curve ? `M${points[0]} C${curve} ${points.at(-1)}` : `M${points.map((p) => p.join(",")).join(" L")}`;
  const mark = `url(#h-${tone || "gray"})`;
  return `<path d="${d}" fill="none" stroke="${COLOR[tone]}" stroke-width="2" stroke-linejoin="round" ${dash ? 'stroke-dasharray="6 5"' : ""} ${none ? "" : `marker-end="${mark}"`} ${both ? `marker-start="${mark}"` : ""}/>`;
}
const heads = Object.entries(COLOR).map(([k, c]) => `<marker id="h-${k || "gray"}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${c}"/></marker>`).join("");

/** 그림 한 장. svg는 상자 아래에 깔려요. */
export const figure = (w, h, svg, html) => ({ w, h, html: `<div id="fig" style="width:${w}px;height:${h}px"><svg width="${w}" height="${h}"><defs>${heads}</defs>${[svg].flat(9).join("")}</svg>${[html].flat(9).join("")}</div>` });

/** 위에서부터 차례로 묻는 흐름. 걸리면 오른쪽 안내로 빠지고, 다 지나면 마지막 상자로 가요. */
export function ladder(steps, last) {
  const H = 74, GAP = 44, svg = [], html = [];
  steps.forEach((s, i) => {
    const y = 24 + i * (H + GAP);
    html.push(node(24, y, 236, H, `<b><span class="num">${i + 1}</span>${s.ask}</b>`), node(344, y, 272, H, s.stop, "err"));
    svg.push(arrow([[260, y + H / 2], [342, y + H / 2]], { tone: "err" }), arrow([[142, y + H], [142, y + H + GAP - 2]]));
    html.push(label(300, y + H / 2, s.hit, "err"), label(142, y + H + GAP / 2 - 1, s.pass));
  });
  const y = 24 + steps.length * (H + GAP);
  html.push(node(24, y, 592, last.h ?? 84, last.html, "ok"));
  return figure(640, y + (last.h ?? 84) + 24, svg, html);
}
