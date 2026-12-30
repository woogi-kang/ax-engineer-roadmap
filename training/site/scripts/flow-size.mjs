// 흐름도가 강의 칸(노트북에서 882px)에 들어가는지 그리지 않고 어림해요. 가로 도해(flowchart LR)만 봐요.
// 글꼴 15px, 칸 안쪽 여백, 화살표 길이는 components/MermaidRenderer.tsx의 설정에 맞췄어요. 실제 폭과 10% 안팎으로 달라요.

/** 한글은 13.5px, 영어와 숫자는 8.2px, 빈칸과 문장 부호는 4.6px로 세요 */
const width = (line) => [...line].reduce((w, c) => w + (/[ㄱ-힣①-⑳]/.test(c) ? 13.2 : /[ .,:;'"|()[\]{}\/·]/.test(c) ? 4.8 : 8.4), 0);
const label = (text) => Math.max(...text.replace(/#quot;/g, '"').replace(/#[lg]t;/g, "<").split(/<br\s*\/?>/).map(width));

const NODE = /([A-Za-z]\w*)(?:(\[\(|\(\(|\(\[|\[|\{|\()(?:"([^"]*)"|([^"\])}]*))(?:\)\]|\)\)|\]\)|\]|\}|\)))?(?::::\w+)?/y;
const EDGE = /\s*(?:<?(?:-{2}[>-]|-\.->|-\.-|==>|~~~)(?:\|"?([^"|]*)"?\|)?|--\s*"([^"]*)"\s*-{2}[>])\s*/y;

function graph(lines) {
  const size = {}, edges = [];
  for (const raw of lines) {
    const line = raw.trim();
    if (!line || /^(?:class|direction|style|linkStyle|classDef)\b/.test(line)) continue;
    let at = 0, from = null, text = "";
    for (;;) {
      NODE.lastIndex = at;
      const n = NODE.exec(line);
      if (!n) break;
      at = NODE.lastIndex;
      const words = n[3] ?? n[4];
      if (words !== undefined) size[n[1]] = n[2] === "((" ? label(words) + 34 : Math.max(153, label(words) + 32);
      if (from) edges.push([from, n[1], text]);
      EDGE.lastIndex = at;
      const e = EDGE.exec(line);
      if (!e) break;
      at = EDGE.lastIndex;
      from = n[1];
      text = e[1] ?? e[2] ?? "";
    }
  }
  return { size, edges };
}

/** 가장 긴 길의 폭. 되돌아오는 화살표는 세지 않아요 */
function longest({ size, edges }) {
  const next = {};
  for (const [a, b, text] of edges) (next[a] ??= []).push([b, text ? label(text) + 36 : 34]);
  const walk = (id, seen) => (size[id] ?? 153) + Math.max(0, ...(next[id] ?? []).filter(([b]) => !seen.has(b)).map(([b, gap]) => gap + walk(b, new Set([...seen, b]))));
  const starts = Object.keys(size).filter((id) => !edges.some(([, b]) => b === id));
  return Math.max(0, ...(starts.length ? starts : Object.keys(size).slice(0, 1)).map((id) => walk(id, new Set([id]))));
}

/** 가로 도해의 어림 폭(px). 세로 도해나 다른 종류는 0이에요. */
export function flowWidth(source) {
  const lines = source.split("\n").filter((l) => !/^\s*%%/.test(l));
  const dir = /^\s*(?:flowchart|graph)\s+(\w+)/.exec(lines[0])?.[1];
  if (!dir) return 0;
  let best = 0;
  const outer = [], stack = [];
  for (const line of lines.slice(1)) {
    if (/^\s*subgraph\b/.test(line)) stack.push([]);
    else if (/^\s*end\s*$/.test(line)) {
      const inner = stack.pop() ?? [];
      const own = inner.find((l) => /^\s*direction\s/.test(l));
      if (own) { if (/\b(?:LR|RL)\b/.test(own)) best = Math.max(best, longest(graph(inner)) + 40); } else (stack.at(-1) ?? outer).push(...inner);
    } else (stack.at(-1) ?? outer).push(line);
  }
  return Math.round(/LR|RL/.test(dir) ? Math.max(best, longest(graph(outer)) + 16) : best);
}

/** 글자로 그린 흐름도인지: 화살표가 둘 이상이거나, 화살표와 갈래가 같이 있거나, 상자나 줄표로 이었어요. 폴더 구조(├──)만 있으면 걸리지 않아요. */
export function isTextFlow(text) {
  if (/^\s*\$ /.test(text)) return false; // 터미널 기록
  const arrows = text.replaceAll(">", "⟩").match(/[─-]+[▶⟩]|[◀<][─-]{2,}|[→⇒▼▲◀▶]/g) ?? [];
  const boxes = text.match(/[┌┐┘][─━]|[─━][┐┘]/g) ?? [];
  const lines = text.replace(/[├└]──/g, "").match(/──+/g) ?? [];
  return arrows.length > 1 || boxes.length > 1 || lines.length > 1 || (arrows.length > 0 && /[└├]─/.test(text));
}
