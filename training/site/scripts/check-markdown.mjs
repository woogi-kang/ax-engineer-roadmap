// 빌드 전에 마크다운 원본에서 화면이 깨질 곳을 찾아요. 빌드는 통과해도 학습자에게는 화면이 깨져 보이거나 명령이 멈추는 여섯 가지예요.
// 1) Mermaid 문법 오류: 브라우저가 그림 대신 원본 코드를 보여 줘요.
// 2) 닫히지 않는 굵게 표시: **값(단위)**은 처럼 기호 뒤에 조사가 바로 붙으면 ** 가 글자로 나와요. GitHub에서도 같아요.
// 3) 없는 그림: 미니 프로젝트는 "그림 준비 중" 칸이, GitHub에서는 깨진 그림이 나와요.
// 4) 터미널에 붙여 넣는 칸의 `명령 # 설명`: 맥의 zsh는 # 뒤까지 명령으로 읽어요. "## 강사용" 아래와 만드는 사람이 보는 문서는 보지 않아요.
// 5) 글자로 그린 흐름도: 휴대폰과 좁은 창에서 줄이 접혀 화살표가 어긋나요. 강의의 설명 부분만 봐요. 실습과 문제 해결의 칸은 실행 결과예요.
// 6) 칸보다 넓은 가로 도해: 글자가 작아지거나 오른쪽이 잘려요. 폭은 flow-size.mjs가 어림해요.
// 쓰는 법: node scripts/check-markdown.mjs [파일이나 폴더 ...]
import fs from "node:fs";
import path from "node:path";
import DOMPurify from "dompurify";
import remarkGfm from "remark-gfm";
import remarkParse from "remark-parse";
import { unified } from "unified";
import { visit } from "unist-util-visit";
import { flowWidth, isTextFlow } from "./flow-size.mjs";

// Node에는 DOM이 없어요. 문법만 보므로 글자 소독은 건너뛰어요.
DOMPurify.addHook = () => {};
DOMPurify.sanitize = (text) => text;
const { default: mermaid } = await import("mermaid");

const TRAINING = path.resolve(import.meta.dirname, "../..");
const ROOT = path.resolve(TRAINING, "..");
const SKIP = new Set(["node_modules", ".git", ".claude", ".venv", "out", ".next", "slides", "decks"]);
const DOCS = ["roadmap", "technical-foundations", "start-here", "delivery-lifecycle", "toolkit", "projects", "tracks", "case-studies", "organization-maturity", "learning-paths", "research"];
// 아직 못 찍은 그림이에요. 찍어서 넣으면 여기서도 지워요.
const WAITING = new Map([]);
const args = process.argv.slice(2);
const targets = args.length ? args.map((f) => path.resolve(f)) : [TRAINING, ...DOCS.map((d) => path.join(ROOT, d))];

function markdown(target) {
  const stat = fs.statSync(target, { throwIfNoEntry: false });
  if (!stat) throw new Error(`check-markdown: ${target}이 없어요.`);
  if (stat.isFile()) return target.endsWith(".md") ? [target] : [];
  return fs.readdirSync(target, { withFileTypes: true })
    .filter((entry) => !SKIP.has(entry.name) && !entry.isSymbolicLink())
    .flatMap((entry) => markdown(path.join(target, entry.name)));
}

// 물결표 하나는 취소선으로 읽지 않아요(lib/markdown.ts와 같아요)
const parser = unified().use(remarkParse).use(remarkGfm, { singleTilde: false });
/** 문단의 글자만 이어요. 코드와 링크는 한 글자로 바꿔서 파이썬의 ** 를 굵게 표시로 잘못 보지 않게 해요. */
const plain = (node) => node.type === "text" ? node.value
  : node.type === "inlineCode" || node.type === "html" ? "x"
  : (node.children ?? []).map(plain).join("");

const SHELL = new Set(["bash", "sh", "zsh", "shell", "console", "terminal"]);
// 만드는 사람이 보는 문서예요. 수강생이 따라 치는 칸이 없어요.
const INTERNAL = /^training\/(?:[^/]+\.md$|(?:site\/scripts|scope)\/|site\/README\.md$)/;
/** 터미널에 붙여 넣는 칸에서 `명령 # 설명`인 줄을 찾아요. 맥의 zsh는 붙여 넣은 # 뒤까지 명령으로 읽어요.
 *  따옴표와 heredoc 안, 주소(…/#이름)와 ${#값}의 #은 설명이 아니에요. */
function notedCommands(code) {
  const found = [];
  let quote = "", ends = [];
  code.split("\n").forEach((line, at) => {
    if (ends.length) {
      if (line.trim() === ends[0]) ends.shift();
      return;
    }
    let bare = true; // 이 줄에 아직 명령이 없어요
    for (let i = 0; i < line.length; i++) {
      const c = line[i];
      if (c === "\\" && quote !== "'") { i++; bare = false; continue; }
      if (quote) { if (c === quote) quote = ""; bare = false; continue; }
      if (c === '"' || c === "'" || c === "`") { quote = c; bare = false; continue; }
      if (c === "#" && (i === 0 || /\s/.test(line[i - 1]))) {
        if (!bare) found.push([at, line.trim()]);
        break;
      }
      const doc = c === "<" && line[i - 1] !== "<" && /^<<-?\s*(["']?)([A-Za-z_][\w.-]*)\1/.exec(line.slice(i)); // $((1<<2))의 숫자는 heredoc이 아니에요
      if (doc) { ends.push(doc[2]); i += doc[0].length - 1; }
      if (!/\s/.test(c)) bare = false;
    }
  });
  return found;
}

// 흐름도 규칙을 지키는 글: 강의, 번외, 미니 프로젝트, AX 강의, 로드맵의 기술 기초
const FLOW_DOCS = /^(?:training\/(?:\d+-[^/]+|extras\/[^/]+|projects\/[^/]+|cases\/[^/]+)\/README\.md|training\/site\/content\/ax\/.+\.md|technical-foundations\/.+\.md)$/;
const OUTPUT_SECTION = /^(?:실습|문제 해결|명령어 요약|단축키 요약|강사용)/;
const FLOW_MAX = 960; // 이보다 넓으면 882px 칸에서 글자가 90% 아래로 줄어요

const files = targets.flatMap(markdown);
const errors = [];
let diagrams = 0;
const waiting = new Set();
for (const file of files) {
  const name = path.relative(ROOT, file);
  const blocks = [];
  let lesson = !INTERNAL.test(name.split(path.sep).join("/"));
  const flowDoc = FLOW_DOCS.test(name.split(path.sep).join("/"));
  let section = "";
  visit(parser.parse(fs.readFileSync(file, "utf8")), (node) => {
    if (node.type === "code" && node.lang === "mermaid") blocks.push(node);
    if (node.type === "heading" && node.depth === 2) section = plain(node).trim();
    if (node.type === "heading" && node.depth === 2 && plain(node) === "강사용") lesson = false;
    if (flowDoc && name.startsWith("training") && node.type === "code" && (!node.lang || node.lang === "text") && !OUTPUT_SECTION.test(section) && isTextFlow(node.value))
      errors.push(`${name}:${node.position.start.line} 글자로 그린 흐름도 ${node.value.trim().split("\n")[0].slice(0, 60)}`);
    if (lesson && node.type === "code" && SHELL.has(node.lang?.toLowerCase())) for (const [at, line] of notedCommands(node.value))
      errors.push(`${name}:${node.position.start.line + 1 + at} 명령 뒤 설명 ${line}`);
    if (node.type === "image" && !/^([a-z]+:|\/|#)/i.test(node.url)) {
      const image = path.resolve(path.dirname(file), decodeURI(node.url.split(/[?#]/)[0]));
      const base = path.basename(image), found = fs.existsSync(image);
      if (!found && WAITING.has(base)) waiting.add(base);
      else if (!found) errors.push(`${name}:${node.position.start.line} 없는 그림 ${node.url}`);
      else if (WAITING.has(base)) errors.push(`${name}:${node.position.start.line} ${base}이 생겼어요. check-markdown.mjs의 WAITING에서 지우세요`);
    }
    if (!["paragraph", "heading", "tableCell"].includes(node.type)) return;
    for (const [raw] of plain(node).matchAll(/\*\*[^\s*](?:[^*\n]*[^\s*])?\*\*/g))
      errors.push(`${name}:${node.position.start.line} 닫히지 않는 굵게 표시 ${raw}`);
  });
  for (const node of blocks) {
    diagrams++;
    const wide = flowDoc ? flowWidth(node.value) : 0;
    if (wide > FLOW_MAX) errors.push(`${name}:${node.position.start.line} 칸보다 넓은 도해 약 ${wide}px (${FLOW_MAX}px까지)`);
    try {
      await mermaid.parse(node.value);
    } catch (error) {
      errors.push(`${name}:${node.position.start.line} 도해 문법 오류 ${String(error.message).split("\n").slice(0, 3).join("\n    ")}`);
    }
  }
}
if (!args.length && !diagrams) errors.push("도해를 하나도 찾지 못했어요. 찾는 폴더를 확인하세요.");
if (errors.length) {
  console.error(`check-markdown: ${errors.length}개 오류\n  ${errors.join("\n  ")}\n
고치는 법
  굵게 표시: 괄호, 코드, 링크를 ** 밖으로 빼요. 예) **멱등성**(Idempotency)이, **동작 번호** \`K1\`은, [**실습**](주소)에서
  도해: 화살표 글에 괄호가 있으면 큰따옴표로 감싸요. 예) -->|"승인 (버전 일치)"|
  글자로 그린 흐름도: \`\`\`mermaid 칸으로 옮겨요. 규칙은 training/COURSE-WORKFLOW.md "흐름도"에 있어요.
  칸보다 넓은 도해: flowchart LR을 TB로 바꾸거나, 칸을 합치거나, 화살표 글을 <br/>로 나눠요. 고친 모양은 node scripts/flow-preview.mjs로 봐요.
  명령 뒤 설명: # 뒤의 말을 칸 밖의 글이나 표로 옮겨요. 파일 내용을 보여 주는 칸이면 bash 대신 dotenv, gitignore, yaml처럼 그 파일의 언어로 적어요.
  그림: 미니 프로젝트 도해는 scripts/project-figures/shoot.mjs로 찍어요.`);
  process.exit(1);
}
console.log(`check-markdown: 문서 ${files.length}개, 도해 ${diagrams}개를 확인했어요.${waiting.size ? ` 아직 못 찍은 그림 ${waiting.size}개: ${[...waiting].map((f) => `${f}(${WAITING.get(f)})`).join(", ")}` : ""}`);
