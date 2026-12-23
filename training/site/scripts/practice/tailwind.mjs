// React·Next.js 실습 칸의 Tailwind예요. 사이트에는 Tailwind를 설치하지 않고, 진짜 Tailwind로 한 번 만든 CSS(engines/practice-tailwind.css)를 써요.
// practice-check.mjs는 교안과 실습 칸에 적힌 클래스가 이 CSS에 있는지 봐요. 빠졌다고 나오면 Tailwind가 깔린 앱(React 5강의 my-cafe 등)을 주고 다시 만들어요.
//   node scripts/practice/tailwind.mjs ~/my-cafe
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { tsxLanguage } from "@codemirror/lang-javascript";

const ROOT = path.resolve(import.meta.dirname, "../../..");
const CSS_FILE = path.resolve(import.meta.dirname, "../../engines/practice-tailwind.css");
const TRACKS = ["React", "Next.js", "Supabase", "Firebase"];
const FIRST = "84-tailwind-css"; // 이 강의 앞에서는 Tailwind를 쓰지 않아요

// Tailwind 이름이 아닌 클래스예요. 앞은 직접 만든 CSS의 이름, 뒤는 교안이 일부러 틀리게 적은 이름이에요.
const NOT_TAILWIND = new Set(["menu", "menu-title", "card", "card-name", "card-price", "text-ambr-900", "rounded-ful", "margin-top:", "8px"]);

// 교안에 나온 이름만 넣으면 값을 바꿔 볼 때 화면이 그대로예요. 배운 종류는 옆의 값까지 함께 만들어요.
const SPACE = "{0,0.5,1,1.5,2,2.5,3,3.5,4,5,6,7,8,9,10,11,12,14,16,20,24}";
const COLOR = "{gray,zinc,red,orange,amber,yellow,green,blue,indigo,purple,pink}-{50,100,200,300,400,500,600,700,800,900,950}";
const NEARBY = [
  `{p,px,py,pt,pr,pb,pl,m,mx,my,mt,mr,mb,ml,gap,gap-x,gap-y,space-x,space-y}-${SPACE}`, "{mx,my,ml,mr,mt,mb}-auto",
  "{w,h}-{0,4,5,6,8,10,12,16,20,24,28,32,36,40,44,48,56,64,72,80,96,full,auto,fit,screen}", "w-{1/2,1/3,2/3,1/4,3/4}",
  "min-h-{full,screen}", "max-w-{xs,sm,md,lg,xl,2xl,3xl,4xl,5xl,full,none}",
  "text-{xs,sm,base,lg,xl,2xl,3xl,4xl,5xl,6xl,left,center,right}", "font-{light,normal,medium,semibold,bold,extrabold,mono,sans,serif}",
  "leading-{4,5,6,7,8,9,10,none,tight,snug,normal,relaxed,loose}", "tracking-{tight,normal,wide}",
  `{,hover:}{bg,text,border}-{${COLOR},white,black,transparent}`, "disabled:bg-gray-{300,400}", "{,hover:,disabled:}opacity-{0,25,40,50,60,70,75,80,90,100}",
  "border{,-0,-2,-4,-t,-r,-b,-l,-dashed,-dotted,-solid}", "{,hover:}shadow{,-xs,-sm,-md,-lg,-xl,-2xl,-none}",
  "rounded{,-none,-xs,-sm,-md,-lg,-xl,-2xl,-3xl,-full,-t-lg,-b-lg}", "{,sm:,md:}{block,inline,inline-block,flex,inline-flex,grid,hidden,flex-row,flex-col}",
  "flex-{1,auto,none,wrap,nowrap}", "{shrink,grow}{,-0}", "items-{start,center,end,baseline,stretch}", "justify-{start,center,end,between,around,evenly}",
  "self-{start,center,end}", "{,sm:,md:}grid-cols-{1,2,3,4,5,6}", "col-span-{1,2,3,4,full}",
  "{,hover:}{underline,no-underline,line-through}", "{italic,uppercase,lowercase,capitalize,truncate}", "whitespace-{normal,nowrap,pre-wrap}", "break-{words,all}",
  "list-{none,disc,decimal,inside}", "{,disabled:}cursor-{pointer,default,not-allowed}", "transition{,-colors,-all}", "overflow-{auto,hidden,x-auto,y-auto}",
  "{relative,absolute,static}", "object-{cover,contain}",
];

/** TSX의 className에 통째로 적힌 이름을 모아요. 조각낸 이름(bg-${color}-500)과 비교에 쓴 글자(tab === "menu")는 뺄게요. */
export function classNamesIn(code) {
  const names = new Set();
  const add = (text) => {
    for (const name of text.split(/\s+/)) if (name && !name.includes("\0")) names.add(name);
  };
  const strings = (node) => {
    // line.includes("0원")처럼 값을 묻는 메서드의 글자는 클래스가 아니에요. cn("p-2")처럼 함수로 묶은 이름은 모아요.
    if (node.name === "ArgList" && node.prevSibling?.name === "MemberExpression") return;
    if (node.name === "String") add(code.slice(node.from + 1, node.to - 1));
    if (node.name === "TemplateString") {
      let text = "", at = node.from + 1;
      for (let child = node.firstChild; child; child = child.nextSibling) {
        if (child.name !== "Interpolation") continue;
        text += code.slice(at, child.from) + "\0";
        at = child.to;
      }
      add(text + code.slice(at, node.to - 1));
    }
    for (let child = node.firstChild; child; child = child.nextSibling) {
      const compared = node.name === "BinaryExpression" && /^(?:String|TemplateString)$/.test(child.name) && node.getChildren("CompareOp").length;
      if (!compared) strings(child);
    }
  };
  tsxLanguage.parser.parse(code).iterate({
    enter({ node }) {
      if (node.name !== "JSXAttribute") return;
      const [name, value] = [node.firstChild, node.lastChild];
      if (code.slice(name.from, name.to) !== "className") return;
      if (value.name === "JSXAttributeValue") add(code.slice(value.from + 1, value.to - 1));
      else strings(value);
    },
  });
  return names;
}

/** 슬라이드 HTML에서 화면에 보이는 글자만 남겨요. 글자마다 색을 입힌 코드도 한 줄로 이어져요. */
const plain = (html) => [...html.replace(/<\/(?:p|div|td|li)>|<br\s*\/?>/g, "\n").matchAll(/(?:^|>)([^<]*)/g)].map((m) => m[1]).join("")
  .replace(/&#(\d+);/g, (_, code) => (code === "160" ? " " : String.fromCodePoint(code))).replace(/&(lt|gt|quot|amp);/g, (_, name) => ({ lt: "<", gt: ">", quot: '"', amp: "&" })[name]);

/** Tailwind를 쓰는 강의의 교안, 슬라이드, 확인 문제, 실습 칸이에요. */
function lessonTexts() {
  const { chapters } = JSON.parse(fs.readFileSync(path.join(ROOT, "curriculum.json"), "utf8"));
  const out = [];
  for (const { dir, track } of chapters.slice(chapters.findIndex((c) => c.dir === FIRST))) {
    if (!TRACKS.includes(track)) continue;
    const add = (name, toText = (raw) => raw) => {
      const file = path.join(ROOT, dir, name);
      if (fs.existsSync(file)) out.push({ where: `${dir}/${name}`, text: toText(fs.readFileSync(file, "utf8")) });
    };
    add("README.md");
    add("quiz.json", (raw) => raw.replace(/\\n/g, "\n").replace(/\\"/g, '"'));
    for (const name of fs.readdirSync(path.join(ROOT, dir, "slides")).sort()) if (name.endsWith(".html")) add(`slides/${name}`, plain);
    const practice = path.join(ROOT, dir, "practice.json");
    if (!fs.existsSync(practice)) continue;
    const { kind, cells } = JSON.parse(fs.readFileSync(practice, "utf8"));
    for (const cell of cells) if ((cell.kind ?? kind) === "react") out.push({ where: `${dir}/practice.json ${cell.id}`, text: cell.goal ?? "", code: cell.code ?? "" });
  }
  return out;
}

/** 클래스마다 처음 나온 자리예요. 줄 끝이 …로 잘린 슬라이드 코드의 이름은 빼요. */
function usedClasses() {
  const used = new Map();
  for (const { where, text, code } of lessonTexts()) {
    const names = [...text.matchAll(/class(?:Name)?="([^"\n]*)"/g)].flatMap((m) => m[1].split(/\s+/)).filter((name) => /^[\w:./%#[\]()-]+$/.test(name) && !name.includes("..."));
    for (const name of [...names, ...(code ? classNamesIn(code) : [])]) if (name && !NOT_TAILWIND.has(name) && !used.has(name)) used.set(name, where);
  }
  return used;
}

const hasClass = (css, name) => {
  const selector = "." + name.replace(/[^\w-]/g, "\\$&");
  for (let at = css.indexOf(selector); at >= 0; at = css.indexOf(selector, at + 1)) if (!/[\w\\-]/.test(css[at + selector.length] ?? "")) return true;
  return false;
};

/** 교안과 실습 칸에는 있는데 실습 칸의 CSS에 없는 클래스를 찾아요. practice-check.mjs가 불러요. */
export function missingClasses() {
  const css = fs.readFileSync(CSS_FILE, "utf8");
  return [...usedClasses()].filter(([name]) => !hasClass(css, name)).map(([name, where]) => `${name}  ${where}`);
}

if (import.meta.main) {
  const app = process.argv[2];
  if (!app) throw new Error("Tailwind가 깔린 앱 폴더를 적어 주세요. 예) node scripts/practice/tailwind.mjs ~/my-cafe");
  const require = createRequire(path.resolve(app, "package.json"));
  const { version } = require("tailwindcss/package.json");
  const { compile } = require("tailwindcss");
  const entry = `@import "tailwindcss";\n${NEARBY.map((names) => `@source inline("${names}");`).join("\n")}`;
  const { build } = await compile(entry, {
    base: path.resolve(app),
    loadStylesheet: async (id, base) => {
      const file = require.resolve("tailwindcss/index.css");
      return { path: file, base, content: fs.readFileSync(file, "utf8") };
    },
  });
  // 본문에 `flex`처럼 이름만 적은 것도 넣어요. Tailwind가 모르는 낱말은 규칙을 만들지 않아요.
  const words = lessonTexts().flatMap(({ text }) => text.match(/[a-z][\w:./%#[\]()-]*[\w\])]/g) ?? []);
  const css = build([...usedClasses().keys(), ...words].sort());
  fs.writeFileSync(CSS_FILE, `/* Tailwind CSS ${version}. scripts/practice/tailwind.mjs로 만들어요. 직접 고치지 않아요. */\n${css}`);
  const missing = missingClasses();
  console.log(`practice-tailwind.css: ${(css.length / 1024).toFixed(0)}KB, 교안에 나온 클래스 ${usedClasses().size}개, 빠진 클래스 ${missing.length}개${missing.map((line) => "\n  " + line).join("")}`);
  if (missing.length) process.exit(1);
}
