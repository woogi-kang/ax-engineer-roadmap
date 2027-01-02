// 코드 칸에 VS Code처럼 문법 색을 입히는 rehype 플러그인이에요(빌드할 때 한 번, 브라우저에서는 아무것도 안 돌아요).
// 코드 칸은 밝은 화면에서도 어두운 판(VS Code Dark+)이라, 테마는 dark-plus 하나만 써요. 색은 shiki가 span마다 적어 줘요.
// pre와 code의 속성(language- 이름)은 그대로 두고 안쪽 글자만 색 칸(span)으로 바꿔요. 복사 버튼은 textContent를 읽어서 글자만 복사돼요.
// 언어 표시가 없는 코드 칸은 출력이나 그림이에요. 프롬프트(~ $, shop=#, >>>)가 있는 줄만 명령 색을 입혀요.
import { createHighlighter, type Highlighter, type BundledLanguage } from "shiki";
import { visit } from "unist-util-visit";
import { toString } from "hast-util-to-string";
import type { Root, Element, ElementContent } from "hast";

const THEME = "dark-plus";
/** dark-plus가 고른 색을 사이트 코드 칸 색(app/tokens.css의 --syn-*)으로 바꿔요. 실습 편집기와 같은 색이에요. shiki는 소문자 색으로 찾아요. */
const COLORS: Record<string, string> = {
  "#6a9955": "#9aa8be", "#c586c0": "#cdaeff", "#569cd6": "#cdaeff", "#ce9178": "#a5e0ae", "#d7ba7d": "#a5e0ae", "#d16969": "#a5e0ae",
  "#b5cea8": "#f7bd7f", "#4fc1ff": "#f7bd7f", "#dcdcaa": "#9cc1ff", "#4ec9b0": "#8fd3e8", "#9cdcfe": "#e6ecf5", "#d4d4d4": "#e6ecf5", "#808080": "#9aa8be", "#f44747": "#ff9b8f", "#646695": "#cdaeff",
};
/** 터미널 기록의 프롬프트 색(VS Code 터미널의 초록 계열) */
const PROMPT = "#6fdcaa";
const LANGS = ["bash", "python", "sql", "yaml", "json", "powershell", "nginx", "html", "markdown", "css", "javascript", "typescript", "tsx", "jsx", "dotenv"] as const;
const ALIAS: Record<string, string> = { sh: "bash", shell: "bash", console: "bash", py: "python", yml: "yaml", ps: "powershell", md: "markdown", "`markdown": "markdown", js: "javascript", ts: "typescript" };

let hl: Promise<Highlighter> | null = null;
const getHl = () => (hl ??= createHighlighter({ themes: [THEME], langs: [...LANGS] }));

/** 명령 카드처럼 언어 표시가 없는 한 줄 코드의 언어를 짐작해요. 모르면 색을 안 입혀요. */
export function guessLang(code: string): string | null {
  const s = code.trim();
  if (/^<[A-Za-z>/!]/.test(s)) return "tsx";
  if (/^(export\s+(default\s+|function\s+|const\s+|let\s+|type\s+|interface\s+|class\s+|async\s+|\{)|import\s+(type\s+)?[\w{*"']|const\s+|let\s+|var\s+|function\s+|async\s+function\b|interface\s+|type\s+\w+\s*=|console\.|document\.|window\.|fetch\(|useState|useEffect|useRef|useMemo|return\s+<)/.test(s)) return "tsx";
  if (/^([.#@:][\w-]+\s*\{|@media\b|@keyframes\b|@import\b|(display|flex|grid|background|color|padding|margin|position)\s*:)/.test(s)) return "css";
  if (/^(\$ |git |gh |docker |uv |cd |ls\b|pwd\b|mkdir |touch |cat |rm |cp |mv |echo |curl |brew |winget |wsl |npm |npx |pnpm |yarn |nvm |node |psql |mysql |source |deactivate\b|export [A-Z_]|code |open |start |explorer|nano |vim |clear\b|exit\b|chmod |which |where |history\b|tree\b|python3? |pip |pytest |uvicorn |fastapi |aws |gcloud |ssh |scp |ssh-keygen |pg_dump |claude )/.test(s)) return "bash";
  if (/^(SELECT|INSERT|UPDATE|DELETE|CREATE|DROP|ALTER|TRUNCATE|BEGIN|COMMIT|ROLLBACK|WITH|SHOW|USE|DESCRIBE|GRANT|EXPLAIN|FROM|WHERE|GROUP BY|ORDER BY|HAVING|LIMIT|JOIN|LEFT JOIN|UNION|CASE|SET)\b/i.test(s)) return "sql";
  if (/^(def |class |for |while |if |elif |else:|import |from \w+ import |return\b|print\(|lambda |with |try:|except\b|@)/.test(s) || /^[A-Za-z_][\w.]*\s*(\(|=[^=]|\[)/.test(s)) return "python";
  return null;
}

/** 고정폭 글꼴에서 한글·전각 문자는 2칸, 영문·기호는 1칸으로 세어요. */
function displayWidth(s: string): number {
  let w = 0;
  for (const ch of s) {
    const c = ch.codePointAt(0)!;
    w += (c >= 0x1100 && c <= 0x11ff) || (c >= 0x2e80 && c <= 0x9fff) || (c >= 0xac00 && c <= 0xd7a3) || (c >= 0xf900 && c <= 0xfaff) || (c >= 0xfe30 && c <= 0xfe6f) || (c >= 0xff00 && c <= 0xff60) ? 2 : 1;
  }
  return w;
}

function langOf(code: Element): string | null {
  const cls = (code.properties?.className as string[] | undefined) ?? [];
  const raw = cls.find((x) => x.startsWith("language-"))?.slice(9) ?? (code.properties?.dataHl as string | undefined) ?? "";
  const l = ALIAS[raw] ?? raw;
  return (LANGS as readonly string[]).includes(l) ? l : null;
}

/** 줄 끝 설명(#, //, --)의 시작 칸을 맞춰요. 원문 띄어쓰기가 줄마다 달라 설명이 들쭉날쭉해 보이던 것을 고쳐요. */
export function alignComments(code: string, lang: string): string {
  const mark = lang === "sql" ? "--" : ["javascript", "typescript", "tsx", "jsx", "json", "css"].includes(lang) ? "//" : "#";
  if (!["bash", "python", "sql", "yaml", "powershell", "javascript", "typescript", "tsx", "jsx", "nginx"].includes(lang)) return code;
  const lines = code.split("\n");
  const re = new RegExp(`^(.*?\\S)(\\s{2,})(${mark.replace(/[.*+?^${}()|[\]\\/]/g, "\\$&")}\\s.*)$`);
  // 따옴표 안의 #은 설명이 아니에요
  const quoteSafe = (head: string) => (head.match(/["'`]/g)?.length ?? 0) % 2 === 0;
  const hits = lines.map((l) => {
    const m = re.exec(l);
    return m && quoteSafe(m[1]) ? m : null;
  });
  if (hits.filter(Boolean).length < 2) return code;
  // 한 묶음(빈 줄로 나뉜 연속 줄)마다 맞춰요
  const out = [...lines];
  let i = 0;
  while (i < lines.length) {
    if (!hits[i]) { i++; continue; }
    let j = i;
    while (j < lines.length && lines[j].trim() !== "") j++;
    const group = hits.slice(i, j).filter(Boolean) as RegExpExecArray[];
    const col = Math.max(...group.map((m) => displayWidth(m[1]))) + 2;
    for (let k = i; k < j; k++) {
      const m = hits[k];
      if (m && col <= 54) out[k] = m[1] + " ".repeat(Math.max(2, col - displayWidth(m[1]))) + m[3];
    }
    i = j;
  }
  return out.join("\n");
}

/** 프롬프트가 있는 터미널 기록이면 [프롬프트 길이 함수, 명령 언어]를 돌려줘요. */
const PROMPTS: [RegExp, string][] = [
  [/^(\S*\s?\$ )/, "bash"],
  [/^([\w-]+=[*!]?[#>] )/, "sql"],
  [/^(mysql> )/, "sql"],
  [/^(>>> |\.\.\. )/, "python"],
  [/^(PS [^>]*> )/, "powershell"],
];
export function sessionLang(text: string): boolean {
  return text.split("\n").some((l) => PROMPTS.some(([re]) => re.test(l)));
}

type Tok = { content: string; color?: string; fontStyle?: number };
const span = (t: Tok): ElementContent => ({
  type: "element",
  tagName: "span",
  properties: t.color ? { style: `color:${t.color}${t.fontStyle && t.fontStyle & 1 ? ";font-style:italic" : ""}` } : {},
  children: [{ type: "text", value: t.content }],
});

/** 터미널 기록: 프롬프트는 초록, 명령은 그 언어 색, 출력 줄은 글자색 그대로예요. */
function sessionHast(h: Highlighter, text: string): ElementContent[] {
  const out: ElementContent[] = [];
  text.split("\n").forEach((line, i) => {
    if (i) out.push({ type: "text", value: "\n" });
    const hit = PROMPTS.map(([re, lang]) => [re.exec(line), lang] as const).find(([m]) => m);
    const kids: ElementContent[] = [];
    if (hit) {
      const [m, lang] = hit;
      kids.push(span({ content: m![1], color: PROMPT }));
      const rest = line.slice(m![1].length);
      if (rest) for (const t of h.codeToTokensBase(rest, { lang: lang as BundledLanguage, theme: THEME, colorReplacements: COLORS })[0] ?? []) kids.push(span(t));
    } else if (line) kids.push({ type: "text", value: line });
    out.push({ type: "element", tagName: "span", properties: { className: hit ? ["line", "ln-cmd"] : ["line"] }, children: kids });
  });
  return out;
}

/** 셸 코드 칸에서 명령이 시작하는 줄에 ln-cmd를 붙여요(.sh, .cmd는 다른 곳에서 쓰는 이름이라 피해요). CSS가 그 줄 앞에 프롬프트($)를 그려요(복사에는 안 들어가요).
 *  설명만 있는 줄, 빈 줄, 앞 줄이 \ 로 끝나 이어지는 줄에는 붙이지 않아요. */
function markPrompts(lines: ElementContent[]) {
  let cont = false; // 앞 줄이 \ 로 끝났어요
  let doc: string | null = null; // <<EOF 로 시작한 여러 줄 입력의 끝 말
  for (const l of lines) {
    if (l.type !== "element" || l.tagName !== "span") continue;
    const t = toString(l);
    if (doc) {
      if (t.trim() === doc) doc = null;
      continue;
    }
    // shiki는 줄 칸의 이름을 class 글자로 적어 둬요
    if (t.trim() && !cont && !/^\s*#/.test(t)) l.properties.class = `${(l.properties.class as string | undefined) ?? "line"} ln-cmd`;
    cont = /\\\s*$/.test(t);
    doc = /<<-?\s*['"]?(\w+)['"]?/.exec(t)?.[1] ?? null;
  }
}

function inside(h: Highlighter, text: string, lang: string): ElementContent[] {
  const out = h.codeToHast(text, { lang, theme: THEME, colorReplacements: COLORS });
  let inner: ElementContent[] = [];
  visit(out, "element", (el: Element) => {
    if (el.tagName === "code") {
      inner = el.children;
      return false;
    }
  });
  return inner;
}

export function rehypeHighlight() {
  return async (tree: Root) => {
    const jobs: { code: Element; pre: boolean }[] = [];
    visit(tree, "element", (el: Element, _i, parent) => {
      if (el.tagName !== "code") return;
      const pre = !!parent && (parent as Element).tagName === "pre";
      if (langOf(el) || (pre && sessionLang(toString(el)))) jobs.push({ code: el, pre });
    });
    if (!jobs.length) return;
    const h = await getHl();
    for (const { code, pre } of jobs) {
      const lang = langOf(code);
      const text = toString(code).replace(/\n$/, "");
      if (!lang) {
        code.children = sessionHast(h, text);
        code.properties.dataKind = "term";
      } else {
        code.children = inside(h, pre ? alignComments(text, lang) : text, lang);
        if (pre && (lang === "bash" || lang === "powershell")) markPrompts(code.children);
      }
      const cls = ((code.properties.className as string[] | undefined) ?? []).filter((c) => c !== "hl");
      code.properties.className = [...cls, "hl"];
    }
  };
}

const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const escAttr = (s: string) => esc(s).replace(/"/g, "&quot;").replace(/'/g, "&#39;");

/** 문제 칸처럼 마크다운 밖의 코드 글을 색 칸 HTML(code 안쪽)로 바꿔요. 언어를 모르면 글자만 그대로 돌려줘요.
 *  "~/practice $ 명령"처럼 프롬프트가 있는 터미널 기록은 프롬프트를 초록, 명령만 그 언어 색으로 칠하고 출력 줄은 그대로 둬요. */
export async function highlightCode(code: string, fallback: string | null): Promise<string> {
  const h = await getHl();
  const text = code.replace(/\n$/, "");
  const html = (kids: ElementContent[]) => kids.map(toHtml).join("");
  if (sessionLang(text)) return html(sessionHast(h, text));
  const lines = text.split("\n");
  const first = lines.find((l) => l.trim() && !/^\s*(#|--)/.test(l)) ?? "";
  const lang = guessLang(first) ?? fallback;
  if (!lang) return esc(text);
  return html(inside(h, alignComments(text, lang), lang));
}

function toHtml(n: ElementContent): string {
  if (n.type === "text") return esc(n.value);
  if (n.type !== "element") return "";
  const rawCls = n.properties.className ?? n.properties.class;
  const cls = Array.isArray(rawCls) ? rawCls.join(" ") : typeof rawCls === "string" ? rawCls : "";
  const style = n.properties.style as string | undefined;
  const attrs = (cls ? ` class="${escAttr(cls)}"` : "") + (style ? ` style="${escAttr(style)}"` : "");
  return `<${n.tagName}${attrs}>${n.children.map(toHtml).join("")}</${n.tagName}>`;
}
