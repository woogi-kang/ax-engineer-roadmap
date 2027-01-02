// 확정 디자인으로 옮기지 않은 화면이 남았는지 세요. 새 틀 표시가 없거나 예전 틀의 이름이 남아 있으면 실패로 끝나요.
// 화면을 옮기면 STILL_OLD에서 그 줄을 지워요. 목록이 비면 예전 틀은 하나도 없는 거예요.
import fs from "node:fs";
import path from "node:path";
import { parse } from "parse5";

const OUT = path.join(import.meta.dirname, "..", "out");

/** 화면 종류: [주소, 이름, 새 틀에만 있는 이름]. 위에서부터 먼저 맞는 것을 써요. */
const FRAMES = [
  [/^\/$/, "첫 화면", "home-head"],
  [/^\/(404|_not-found)\/$/, "없는 주소", "nf"],
  [/^\/start\/$/, "시작하기", "st-paths"],
  [/^\/glossary\/$/, "용어 사전", "gl"],
  [/^\/lectures\/$/, "개발 기초", "lecture-catalog"],
  [/^\/lectures\/projects\/$/, "미니 프로젝트 목록", "pj-lv"],
  [/^\/lectures\/projects\/[^/]+\/$/, "미니 프로젝트", "proj-steps"],
  [/^\/lectures\/cases\/$/, "문제 해결 사례 목록", "pj-lv"],
  [/^\/lectures\/cases\/[^/]+\/$/, "문제 해결 사례", "case-steps"],
  [/^\/lectures\/[^/]+\/$/, "과목", "course-two"],
  [/^\/ax-engineer\/$/, "AX 엔지니어 소개", "axe-path"],
  [/^\/(chapters|extras)\/[^/]+\/$/, "강의", "rd"],
  [/^\/roadmap\/$/, "로드맵", "rm-route"],
  [/^\/roadmap\/[^/]+\/$/, "로드맵 주제", "tp-page"],
  [/^\/tips\/$/, "실전 심화", "tips-page"],
  [/^\/tips\/harness\/$/, "실전 심화 옛 주소", "moved"],
  [/^\/tips\/harness\/[^/]+\/$/, "실전 심화 글", "rd"],
  [/^\/updates\/$/, "소식", "up"],
  [/^\/updates\/[^/]+\/$/, "소식 글", "ud"],
  [/^\/blog\/$/, "블로그", "bl"],
  [/^\/blog\/[^/]+\/$/, "블로그 글", "bp"],
  [/^\/legal\/$/, "이용 안내", "lg-page"],
  [/^\/ax\/$/, "AX 엔지니어링", "ax-key"],
  [/^\/ax\/sim\/$/, "도입 시뮬레이션 목록", "ax-rows"],
  [/^\/ax\/sim\//, "도입 시뮬레이션", "ax-sim-head"],
  [/^\/ax\/(projects\/[^/]+|lab|workbench)\/$/, "AX 실무 과제", "ax-fold"],
  [/^\/ax\/[^/]+\/$/, "AX 강의", "ax-lesson"],
  [/^\/(cases|library)\/$/, "사례·자료", "lb-d"],
  [/^\/library\/[^/]+\/$/, "사례·자료 목록", "lb-d"],
  [/^\/library\//, "사례·자료 글", "lb-read"],
];

/** 아직 옮기지 않아 예전 틀을 써도 되는 화면. 옮기는 PR에서 새 틀 이름을 FRAMES에 적고 여기서 지워요. */
const STILL_OLD = [];

/** 예전 틀에만 있던 이름. 새 틀 표시가 있어도 하나라도 남으면 덜 옮긴 화면이에요. */
const OLD_NAMES = ["tpc", "sibs", "goal2", "ckcols", "kn-chips", "up-month", "up-new", "up-same", "up-subject", "harness-text", "eyebrow", "proj-hero", "proj-rail", "ax-pager", "ax-reading", "ax-practice-panel", "cs-group", "cs-links", "lb-diff"];

const mainOf = (node) => {
  if (node.tagName === "main") return node;
  for (const child of node.childNodes ?? []) {
    const found = mainOf(child);
    if (found) return found;
  }
};
const names = (node, set = new Set()) => {
  for (const a of node.attrs ?? []) if (a.name === "class") for (const c of a.value.split(/\s+/)) set.add(c);
  for (const child of node.childNodes ?? []) names(child, set);
  return set;
};

const bad = [];
const count = new Map();
for (const file of fs.readdirSync(OUT, { recursive: true })) {
  if (path.basename(file) !== "index.html" || /^(decks|projects|engines|practice|_next)[\\/]/.test(file)) continue;
  const dir = path.dirname(file).split(path.sep).join("/");
  const url = dir === "." ? "/" : `/${dir}/`;
  const frame = FRAMES.find(([re]) => re.test(url));
  if (!frame) {
    bad.push(`${url} 화면 종류를 몰라요. scripts/check-frames.mjs의 FRAMES에 적어 주세요.`);
    continue;
  }
  const [, name, mark] = frame;
  if (STILL_OLD.includes(name)) {
    count.set(name, (count.get(name) ?? 0) + 1);
    continue;
  }
  const main = mainOf(parse(fs.readFileSync(path.join(OUT, file), "utf8")));
  const used = main ? names(main) : new Set();
  if (!mark || !used.has(mark)) bad.push(`${url} ${name}: 새 틀(${mark ?? "이름 없음"})이 아니에요.`);
  const old = OLD_NAMES.filter((x) => used.has(x));
  if (old.length) bad.push(`${url} ${name}: 예전 틀의 이름이 남았어요(${old.join(", ")}).`);
}
for (const name of STILL_OLD) if (!count.has(name)) bad.push(`STILL_OLD의 "${name}"에 맞는 화면이 없어요. 목록에서 지워 주세요.`);
if (bad.length) {
  console.error(`check-frames: 예전 틀로 남은 화면 ${bad.length}곳\n` + bad.slice(0, 40).map((x) => "  " + x).join("\n"));
  process.exit(1);
}
console.log(`check-frames: 새 틀 확인 끝. 아직 옮기지 않은 화면: ${[...count].map(([n, c]) => `${n} ${c}개`).join(", ") || "없음"}`);
