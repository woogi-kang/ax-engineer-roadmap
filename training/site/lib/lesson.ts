// 챕터와 꿀팁 교안(README)을 사이트에서 읽기 좋게 바꾸는 rehype 플러그인이에요.
// - 코드 칸(pre)마다 언어 이름과 복사 버튼을 붙여요(누르는 동작은 components/CopyCode.tsx).
// - "명령어 요약"의 두 칸 표는 명령 카드로, "문제 해결" 표는 메시지 카드로 바꿔요(휴대폰에서 표가 좁아 읽기 어려워서).
// - "실습"의 ### 단계에는 번호 칸을 붙여요.
import type { Root, Element, ElementContent, Text } from "hast";
import { toString } from "hast-util-to-string";
import { guessLang, sessionLang } from "./highlight";

const h = (tagName: string, className: string | string[] | null, children: ElementContent[] = [], props: Record<string, unknown> = {}): Element => ({
  type: "element",
  tagName,
  properties: { ...(className ? { className: Array.isArray(className) ? className : [className] } : {}), ...props },
  children,
});
const t = (value: string): Text => ({ type: "text", value });
const isEl = (n: unknown, tag?: string): n is Element => !!n && (n as Element).type === "element" && (!tag || (n as Element).tagName === tag);
/** 좁히지 않고 묻기(거짓일 때 타입이 never가 되지 않게) */
const is = (n: unknown, tag?: string): boolean => isEl(n, tag);

// lucide copy, check 아이콘(MIT)
const svg = (paths: string[], cls: string): Element =>
  h(
    "svg",
    cls,
    paths.map((d) => h("path", null, [], { d })),
    { viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 2, strokeLinecap: "round", strokeLinejoin: "round", ariaHidden: "true" },
  );
const COPY = ["M8 4h10a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z", "M4 16V8a2 2 0 0 1 2-2"];
const CHECK = ["M20 6 9 17l-5-5"];
const CHEVRON = ["m9 18 6-6-6-6"];
/** 누르면 펼쳐지는 줄. 강의의 "막힐 때"가 써요(components/lesson/lesson-body.css). */
const fold = (title: ElementContent[], body: ElementContent[]) =>
  h("details", "fold", [h("summary", null, [h("span", null, title), svg(CHEVRON, "go")]), h("div", "fold-b", body)]);
/** 표의 한 칸을 마침표가 있는 한 문장으로 바꿔요. */
const sentence = (cell: ElementContent[]) => h("span", null, [...cell, t(/[.!?]\s*$/.test(toString(h("p", null, cell))) ? " " : ". ")]);
const FLOW_ARROW = ["M5 12h14", "m13 6 6 6-6 6"];
const FLOW_ARROW_DOWN = ["M12 5v14", "m6 13 6 6 6-6"];
const FLOW_ARROW_UP = ["M12 19V5", "m6 11 6-6 6 6"];

function charWidth(ch: string) {
  const cp = ch.codePointAt(0) ?? 0;
  return (cp >= 0x1100 && cp <= 0x11ff) || (cp >= 0x3000 && cp <= 0xd7af) || (cp >= 0xff00 && cp <= 0xffef) ? 2 : 1;
}

function sliceByWidth(line: string, startW: number, endW: number) {
  let w = 0;
  let out = "";
  for (const ch of line) {
    const cw = charWidth(ch);
    if (w >= endW) break;
    if (w + cw > startW) out += ch;
    w += cw;
  }
  return out.trim();
}

type FlowStep = {
  title: string;
  body: string[];
  edgeLabel?: string;
  dir?: "next" | "up";
  muted?: boolean;
};

type ParsedFlow = {
  layout: "row" | "col";
  steps: FlowStep[];
};

const H_ARROW_RE = /\s*(?:─+([^─▶\n]*?)─+▶|─+▶|→)\s*/g;

function splitHorizontalLine(line: string): FlowStep[] | null {
  const matches = [...line.matchAll(H_ARROW_RE)];
  if (matches.length < 1 || matches.length > 5) return null;
  const steps: FlowStep[] = [];
  let cursor = 0;
  let pendingEdge = "";
  for (const m of matches) {
    const idx = m.index ?? 0;
    const part = line.slice(cursor, idx).trim();
    if (!part) return null;
    steps.push({ title: part, body: [], ...(pendingEdge ? { edgeLabel: pendingEdge } : {}) });
    pendingEdge = (m[1] ?? "").trim();
    cursor = idx + m[0].length;
  }
  const tail = line.slice(cursor).trim();
  if (!tail) return null;
  steps.push({ title: tail, body: [], ...(pendingEdge ? { edgeLabel: pendingEdge } : {}) });
  return steps;
}

/** 세로 흐름도(│, ▼, ▲로 이어진 단계)를 세로 카드 흐름으로 파싱해요. */
function parseVerticalFlow(lines: string[]): ParsedFlow | null {
  if (!lines.some((l) => /^\s*▼(?:\s|$)/.test(l))) return null;
  if (lines.some((l) => /[┌┐└┘┬┴┼╭╮╰╯]/.test(l))) return null;

  const steps: FlowStep[] = [];
  let currentLines: string[] = [];
  let pendingEdge: string[] = [];
  let nextDir: "next" | "up" = "next";

  const flushCurrent = () => {
    const cleaned = currentLines.map((l) => l.trim()).filter(Boolean);
    if (!cleaned.length) {
      currentLines = [];
      return;
    }
    const first = cleaned[0];
    const rest = cleaned.slice(1);
    const edgeText = pendingEdge.join(" · ").trim();
    // 첫 줄이 `A ──라벨──▶ B` 형태면 A와 B를 순서대로 분리해 연결해요.
    const hSteps = splitHorizontalLine(first);
    if (hSteps && hSteps.length === 2 && !first.includes("··")) {
      steps.push({
        title: hSteps[0].title,
        body: [],
        ...(edgeText ? { edgeLabel: edgeText } : {}),
        dir: nextDir,
      });
      steps.push({
        title: hSteps[1].title,
        body: rest,
        ...(hSteps[1].edgeLabel ? { edgeLabel: hSteps[1].edgeLabel } : {}),
        dir: "next",
      });
    } else {
      const isMuted = first.includes("··") || first.includes("쓰지 않아요") || first.includes("막아서");
      const normalizedTitle = first.replace(/\s*·{2,}\s*/g, " · ").replace(/\s{2,}/g, " — ");
      steps.push({
        title: normalizedTitle,
        body: rest.map((r) => r.replace(/\s{2,}/g, " — ")),
        ...(edgeText ? { edgeLabel: edgeText } : {}),
        dir: nextDir,
        muted: isMuted,
      });
    }
    currentLines = [];
    pendingEdge = [];
    nextDir = "next";
  };

  for (const raw of lines) {
    const trimmed = raw.trim();
    if (!trimmed) continue;
    const pipeOnly = trimmed.match(/^│\s*(.*)$/);
    if (pipeOnly) {
      flushCurrent();
      if (pipeOnly[1]) pendingEdge.push(pipeOnly[1].trim());
      continue;
    }
    const downOnly = trimmed.match(/^▼\s*(.*)$/);
    if (downOnly) {
      flushCurrent();
      if (downOnly[1]) pendingEdge.push(downOnly[1].trim());
      nextDir = "next";
      continue;
    }
    const upOnly = trimmed.match(/^▲\s*(.*)$/);
    if (upOnly) {
      flushCurrent();
      if (upOnly[1]) pendingEdge.push(upOnly[1].trim());
      nextDir = "up";
      continue;
    }
    currentLines.push(raw);
  }
  flushCurrent();

  if (steps.length < 2 || steps.length > 7) return null;
  return { layout: "col", steps };
}

/** 다열 가로 흐름도, 단일 행 화살표 흐름, 트리 부착 가로 흐름, 세로 흐름도를 카드 목록으로 파싱해요. */
function parseFlowDiagram(text: string): ParsedFlow | null {
  const lines = text.replace(/\n+$/, "").split("\n");
  if (lines.length === 0 || lines.length > 14) return null;

  // 1) 세로 흐름도 (│, ▼, ▲ 기반 — 29-docker-basics, 72-js-json, 87-react-lists, 114-supabase-database 등)
  const vFlow = parseVerticalFlow(lines);
  if (vFlow) return vFlow;

  // 2) 첫 줄이 가로 흐름이고 아래에 트리 항목(├─ / └─)이 붙는 구조 (예: 113-supabase-intro)
  if (
    lines.length >= 2 &&
    lines.slice(1).every((l) => /^\s*[├└]─\s+/.test(l))
  ) {
    const firstSteps = splitHorizontalLine(lines[0]);
    // 줄기에서 갈라지는 그림(─┬)은 한 줄로 펴면 갈래가 사라져서 원문을 보여요.
    if (firstSteps && firstSteps.length >= 2 && !/[┬┴┼]/.test(lines[0])) {
      const subItems = lines
        .slice(1)
        .map((l) => l.replace(/^\s*[├└]─\s+/, "").replace(/\s{2,}/g, " — ").trim());
      firstSteps[firstSteps.length - 1].body.push(...subItems);
      return { layout: "row", steps: firstSteps };
    }
  }

  // 박스 테두리나 세로 분기가 있는 복잡한 2D 도식은 원문 <pre>를 유지해요.
  if (/[┌┐└┘├┤┬┴┼│┃╭╮╰╯▼▲]/.test(text)) return null;

  // 3) 단일 행 화살표 흐름 (예: A ──라벨──▶ B ──▶ C 또는 A ─▶ B ─▶ C)
  if (lines.length === 1) {
    const single = splitHorizontalLine(lines[0]);
    if (single) return { layout: "row", steps: single };
    return null;
  }

  // 4) 다열 가로 흐름: `───` 또는 `──▶` 연결선이 있는 줄에서 컬럼 경계를 찾아요.
  const connIdx = lines.findIndex((l) => /─{2,}▶?|─▶/.test(l));
  if (connIdx === -1) return null;
  const connLine = lines[connIdx];
  const cuts: [number, number][] = [];
  let w = 0;
  let i = 0;
  const chars = [...connLine];
  while (i < chars.length) {
    if (chars[i] === "─") {
      const startW = w;
      while (i < chars.length && (chars[i] === "─" || chars[i] === "▶")) {
        w += charWidth(chars[i]);
        i++;
      }
      if (w - startW >= 2) cuts.push([startW, w]);
    } else {
      w += charWidth(chars[i]);
      i++;
    }
  }
  if (cuts.length < 1 || cuts.length > 4) return null;
  // 어느 줄이든 글자가 칸 경계에 걸리면 낱말이 잘려요. 되돌아오는 화살표(◀)도 카드로는 못 그려요. 이럴 때는 원문을 보여요.
  if (/◀/.test(text) || lines.some((l) => cuts.some(([s, e]) => !/^[\s─▶]*$/.test(sliceByWidth(l, s, e))))) return null;

  const ranges: [number, number][] = [];
  let prev = 0;
  for (const [s, e] of cuts) {
    ranges.push([prev, s]);
    prev = e;
  }
  ranges.push([prev, Infinity]);

  const cols = ranges.map(([s, e]) =>
    lines
      .map((l) => sliceByWidth(l, s, e).replace(/^─+▶?\s*|\s*─+▶?$/g, "").trim())
      .filter(Boolean),
  );
  if (cols.some((c) => c.length === 0)) return null;
  return {
    layout: "row",
    steps: cols.map(([title, ...body]) => ({ title, body })),
  };
}
export const copyButton = (label = "코드 복사", withText = false) =>
  h(
    "button",
    withText ? ["copy", "copy-tx"] : "copy",
    withText
      ? [svg(COPY, "i-copy"), svg(CHECK, "i-ok"), h("span", "cp-t", [t("복사")]), h("span", "cp-ok", [t("복사됨")])]
      : [svg(COPY, "i-copy"), svg(CHECK, "i-ok")],
    { type: "button", ariaLabel: label, title: label },
  );

const LANG: Record<string, string> = { bash: "터미널", sh: "터미널", shell: "터미널", console: "터미널", powershell: "PowerShell", ps: "PowerShell", python: "Python", py: "Python", sql: "SQL", yaml: "YAML", yml: "YAML", nginx: "nginx", html: "HTML", markdown: "Markdown", md: "Markdown", "`markdown": "Markdown", json: "JSON", css: "CSS", javascript: "JavaScript", js: "JavaScript", typescript: "TypeScript", ts: "TypeScript", tsx: "React (TSX)", jsx: "React (JSX)", text: "출력" };
/** 언어 표시가 없는 칸이 무엇인지: 서버·에러 로그, 터미널 기록, 폴더 구조, 흐름도, 출력 순으로 나눠요. */
function plainKind(code: Element | undefined): { label: string; cls: string[]; copy?: boolean } {
  const text = code ? toString(code) : "";
  if (/(?:^|\n)\s*(?:GET|POST|PUT|PATCH|DELETE|HEAD)\s+\/\S*\s+\d{3}\b|^[⨯✓]\s|\b(?:Error|TypeError|SyntaxError|ReferenceError):|\bat\s+\S+\s+\([^)]+:\d+:\d+\)|digest:\s*['"]|(?:^|\n)\s*└\s*ƒ\s|(?:^|\n)\s*▲\s+Next\.js\b|(?:^|\n)\s*Route\s+\(app\)|(?:^|\n)>\s+\S+@\S+\s+\w+|(?:^|\n)\s*⚠\s+eslint\(|╭─\[[^\]]+:\d+:\d+\]/m.test(text)) {
    return { label: "터미널 출력", cls: ["cb", "term"], copy: false };
  }
  if (sessionLang(text)) return { label: "터미널 기록", cls: ["cb", "term"], copy: true };
  if (/(?:^|\n)\s*[├└]──\s+\S/.test(text)) return { label: "폴더 구조", cls: ["cb", "out", "fig"], copy: false };
  if (/[┌┐┘┬┴┼▶▼◀▲━┃╭╮╰╯]|──+/.test(text)) return { label: "흐름도", cls: ["cb", "out", "fig"], copy: false };
  if ((text.match(/\[[^\]\n]*나요\]/g) ?? []).length > 1) return { label: "채울 칸", cls: ["cb", "out"], copy: true };
  return { label: "출력", cls: ["cb", "out"], copy: false };
}

function rows(table: Element) {
  const trs: Element[] = [];
  const walk = (n: Element) => n.children.forEach((c) => isEl(c) && (c.tagName === "tr" ? trs.push(c) : walk(c)));
  walk(table);
  const cells = (tr: Element) => tr.children.filter((c): c is Element => isEl(c, "td") || isEl(c, "th"));
  const [head, ...body] = trs;
  return { head: head ? cells(head).map((c) => toString(c).trim()) : [], body: body.map(cells) };
}
const tableOf = (n: ElementContent): Element | null => (is(n, "table") ? (n as Element) : is(n, "div") && is((n as Element).children[0], "table") ? ((n as Element).children[0] as Element) : null);

/** 명령 칸: 코드 하나만 있으면 복사할 수 있는 코드 줄로, 아니면 그대로 */
function cmdCard(code: Element, desc: Element, keys = false) {
  const only = code.children.filter((c) => !(c.type === "text" && !c.value.trim()));
  const codes = only.filter((c) => isEl(c, "code"));
  const head =
    only.length === 1 && codes.length === 1
      ? h("div", "cmd-c", [h("code", null, (codes[0] as Element).children, keys ? {} : { dataHl: guessLang(toString(codes[0])) ?? undefined }), copyButton("명령 복사")])
      : h(
          "div",
          ["cmd-c", "multi"],
          keys ? code.children : code.children.map((c) => (isEl(c, "code") ? { ...c, properties: { ...c.properties, dataHl: guessLang(toString(c)) ?? undefined } } : c)),
        );
  return h("div", "cmd", [head, h("div", "cmd-d", desc.children)]);
}

export function rehypeLesson() {
  return (tree: Root) => {
    let sec = "";
    let step = 0;
    let numbered = false;
    const out: Root["children"] = [];
    for (const [i, n] of tree.children.entries()) {
      if (isEl(n, "h2")) {
        sec = toString(n).trim();
        step = 0;
        // 글쓴이가 번호를 붙인 절에서는 번호 없는 제목에 번호를 새로 만들지 않아요. 1이 두 번 나와요.
        const next = tree.children.findIndex((m, j) => j > i && isEl(m, "h2"));
        numbered = tree.children.slice(i + 1, next < 0 ? undefined : next).some((m) => isEl(m, "h3") && /^\d+[.)]\s*/.test(toString(m)));
        out.push(n);
        continue;
      }
      const tb = isEl(n) ? tableOf(n as ElementContent) : null;
      if (tb && /^(명령어 요약|단축키 요약)/.test(sec)) {
        const { body } = rows(tb);
        if (body.every((r) => r.length === 2)) {
          out.push(h("div", "cmds", body.map(([a, b]) => cmdCard(a, b, /^단축키/.test(sec)))));
          continue;
        }
      }
      if (tb && /^문제 해결/.test(sec)) {
        const { head, body } = rows(tb);
        if (head.length >= 2) {
          // 앞의 다섯 줄만 먼저 보이고, 나머지는 한 번 더 접어요.
          const folds = body.map((r) => fold(r[0].children, r.slice(1).map((c) => sentence(c.children))));
          const rest = folds.length > 6 ? folds.splice(5) : [];
          out.push(h("div", "folds", [...folds, ...(rest.length ? [fold([t(`오류 ${rest.length}개 더 보기`)], rest)] : [])]));
          continue;
        }
      }
      if (is(n, "h3") && /^실습/.test(sec)) {
        const n3 = n as unknown as Element;
        let no = numbered ? "" : String(++step);
        const first = n3.children[0];
        if (first?.type === "text") {
          const m = /^(\d+)[.)]\s*/.exec(first.value);
          if (m) {
            no = m[1];
            first.value = first.value.slice(m[0].length);
          }
        }
        n3.properties = { ...n3.properties, className: ["step"] };
        n3.children = no ? [h("span", "step-n", [t(no)]), h("span", null, n3.children)] : [h("span", null, n3.children)];
      }
      out.push(n);
    }
    tree.children = out;
    // 코드 칸에 언어 이름과 복사 버튼
    const wrap = (parent: Root | Element) => {
      parent.children.forEach((c, i) => {
        if (!isEl(c)) return;
        if (c.tagName === "pre") {
          const code = c.children.find((x) => isEl(x, "code")) as Element | undefined;
          const cls = (code?.properties?.className as string[] | undefined) ?? [];
          const lang = cls.find((x) => x.startsWith("language-"))?.slice(9) ?? "";
          const shell = ["bash", "sh", "shell", "console", "powershell", "ps"].includes(lang);
          const kind = !lang || lang === "text" ? plainKind(code) : { label: LANG[lang] ?? lang, cls: shell ? ["cb", "cb-shell"] : ["cb"], copy: true };
          const text = code ? toString(code).replace(/\n$/, "") : "";
          const multiLine = text.includes("\n");
          const clsList = [...kind.cls];
          if (multiLine && !clsList.includes("cb-shell") && !clsList.includes("term") && !clsList.includes("out")) clsList.push("cb-lines");
          // 셸 칸과 터미널 기록은 터미널 창처럼 위 띠에 점 세 개를 붙여요
          const dots = clsList.includes("cb-shell") || clsList.includes("term") ? [h("span", "cb-dots", [h("i", null), h("i", null), h("i", null)], { ariaHidden: "true" })] : [];
          const headItems: ElementContent[] = [...dots, h("span", "cb-l", [t(kind.label)])];
          if (kind.copy !== false) headItems.push(copyButton("코드 복사", true));
          const parsedFlow = kind.label === "흐름도" ? parseFlowDiagram(text) : null;
          const bodyEl: ElementContent = parsedFlow
            ? h(
                "ol",
                parsedFlow.layout === "col" ? ["cb-flow", "cb-flow-v"] : "cb-flow",
                parsedFlow.steps.flatMap((step, idx) => {
                  const isCol = parsedFlow.layout === "col";
                  const arrowSvg = !isCol
                    ? FLOW_ARROW
                    : step.dir === "up"
                      ? FLOW_ARROW_UP
                      : FLOW_ARROW_DOWN;
                  const conn =
                    idx > 0
                      ? [
                          h(
                            "li",
                            step.dir === "up" ? ["cb-farr", "cb-farr-up"] : "cb-farr",
                            [
                              svg(arrowSvg, "i-arr"),
                              ...(step.edgeLabel ? [h("span", "cb-flbl", [t(step.edgeLabel)])] : []),
                            ],
                            { ariaHidden: step.edgeLabel ? undefined : "true" },
                          ),
                        ]
                      : [];
                  const card = h("li", step.muted ? ["cb-fstep", "cb-fstep-muted"] : "cb-fstep", [
                    h("span", "cb-fno", [t(step.muted ? "×" : String(idx + 1))]),
                    h("strong", "cb-ft", [t(step.title)]),
                    ...(step.body.length ? [h("div", "cb-fb", step.body.map((line) => h("p", null, [t(line)])))] : []),
                  ]);
                  return [...conn, card];
                }),
              )
            : c;
          const box = h("div", "cb", [h("div", "cb-h", headItems), bodyEl]);
          box.properties = { ...box.properties, className: clsList };
          (parent.children as ElementContent[])[i] = box;
        } else {
          // Mermaid 도해 칸은 MermaidRenderer가 그려요. 코드 칸으로 싸지 않아요
          const names = (c.properties?.className as string[] | undefined) ?? [];
          if (!names.includes("cb") && !names.includes("ax-mermaid")) wrap(c);
        }
      });
    };
    wrap(tree);
  };
}
