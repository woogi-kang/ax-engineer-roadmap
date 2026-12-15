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
const FLOW_ARROW = ["M5 12h14", "m13 6 6 6-6 6"];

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

/** 다열 가로 흐름도(예: `단계1 ───── 단계2 ───── 단계3`)를 카드 목록으로 파싱해요. */
function parseFlowDiagram(text: string): { title: string; body: string[] }[] | null {
  const lines = text.replace(/\n+$/, "").split("\n");
  if (lines.length === 0 || lines.length > 10) return null;
  // 박스 테두리나 세로 분기가 있는 복잡한 도식은 원문 <pre>를 유지해요.
  if (/[┌┐└┘├┤┬┴┼│┃╭╮╰╯▼▲]/.test(text)) return null;

  // 단일 행 화살표 흐름 (예: A → B → C)
  if (lines.length === 1 && /\s*(?:──+▶?|→)\s*/.test(lines[0])) {
    const parts = lines[0].split(/\s*(?:──+▶?|→)\s*/).map((s) => s.trim()).filter(Boolean);
    if (parts.length >= 2 && parts.length <= 5) return parts.map((title) => ({ title, body: [] }));
    return null;
  }

  // 다열 흐름: `───` 또는 `──▶` 연결선이 있는 줄에서 컬럼 경계를 찾아요.
  const connIdx = lines.findIndex((l) => /─{3,}▶?/.test(l));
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
      if (w - startW >= 3) cuts.push([startW, w]);
    } else {
      w += charWidth(chars[i]);
      i++;
    }
  }
  if (cuts.length < 1 || cuts.length > 4) return null;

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
  return cols.map(([title, ...body]) => ({ title, body }));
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
  if (/(?:^|\n)\s*(?:GET|POST|PUT|PATCH|DELETE|HEAD)\s+\/\S*\s+\d{3}\b|^[⨯✓]\s|\b(?:Error|TypeError|SyntaxError|ReferenceError):|\bat\s+\S+\s+\([^)]+:\d+:\d+\)|digest:\s*['"]|(?:^|\n)\s*└\s*ƒ\s/m.test(text)) {
    return { label: "터미널 출력", cls: ["cb", "term"], copy: false };
  }
  if (sessionLang(text)) return { label: "터미널 기록", cls: ["cb", "term"], copy: true };
  if (/(?:^|\n)\s*[├└]──\s+\S/.test(text)) return { label: "폴더 구조", cls: ["cb", "out", "fig"], copy: false };
  if (/[┌┐┘┬┴┼▶▼◀▲━┃╭╮╰╯]|──+/.test(text)) return { label: "흐름도", cls: ["cb", "out", "fig"], copy: false };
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
    const out: Root["children"] = [];
    for (const n of tree.children) {
      if (isEl(n, "h2")) {
        sec = toString(n).trim();
        step = 0;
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
          out.push(
            h(
              "div",
              "fixes",
              body.map((r) =>
                h("div", "fix", [
                  h("div", "fix-m", [h("span", "fix-k", [t(head[0])]), h("div", null, r[0].children)]),
                  h(
                    "dl",
                    null,
                    r.slice(1).flatMap((c, i) => [h("dt", null, [t(head[i + 1] ?? "")]), h("dd", null, c.children)]),
                  ),
                ]),
              ),
            ),
          );
          continue;
        }
      }
      if (is(n, "h3") && /^실습/.test(sec)) {
        const n3 = n as unknown as Element;
        step++;
        let no = String(step);
        const first = n3.children[0];
        if (first?.type === "text") {
          const m = /^(\d+)[.)]\s*/.exec(first.value);
          if (m) {
            no = m[1];
            first.value = first.value.slice(m[0].length);
          }
        }
        n3.properties = { ...n3.properties, className: ["step"] };
        n3.children = [h("span", "step-n", [t(no)]), h("span", null, n3.children)];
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
          const flowSteps = kind.label === "흐름도" ? parseFlowDiagram(text) : null;
          const bodyEl: ElementContent = flowSteps
            ? h(
                "ol",
                "cb-flow",
                flowSteps.flatMap((step, idx) => {
                  const card = h("li", "cb-fstep", [
                    h("span", "cb-fno", [t(String(idx + 1))]),
                    h("strong", "cb-ft", [t(step.title)]),
                    ...(step.body.length ? [h("div", "cb-fb", step.body.map((line) => h("p", null, [t(line)])))] : []),
                  ]);
                  return idx < flowSteps.length - 1
                    ? [card, h("li", "cb-farr", [svg(FLOW_ARROW, "i-arr")], { ariaHidden: "true" })]
                    : [card];
                }),
              )
            : c;
          const box = h("div", "cb", [h("div", "cb-h", headItems), bodyEl]);
          box.properties = { ...box.properties, className: clsList };
          (parent.children as ElementContent[])[i] = box;
        } else if (!c.properties?.className || !(c.properties.className as string[]).includes("cb")) wrap(c);
      });
    };
    wrap(tree);
  };
}
