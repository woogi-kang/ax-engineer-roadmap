// 고친 파일에서 한국어 문장만 뽑아요. humanizer-kr 점검 스크립트가 코드, 경로, 주소의 기호까지 세지 않게 해요.
// node scripts/korean-prose.mjs ../88-react-state-effect/README.md ../88-react-state-effect/quiz.json > /tmp/prose.md
import fs from "node:fs";

/** 태그와 주석을 빼요 */
const untag = (s) => s.split("<").map((x, i) => (i === 0 ? x : /^[a-z/!]/i.test(x) ? x.slice(x.indexOf(">") + 1) : "<" + x)).join("");
const plain = (s) =>
  untag(
    s
      .replace(/^(`{3,}|~{3,})[\s\S]*?^\1`*$/gm, "") // 코드 칸과 도해
      .replace(/!?\[([^\]]*)\]\([^)]*\)/g, "$1")
      .replace(/`[^`\n]+`/g, "코드"),
  )
    .replace(/&#?\w+;/g, "")
    .replace(/https?:\/\/\S+/g, "")
    .replace(/^\s*\|?[\s:|-]+\|?\s*$/gm, "") // 표의 구분 줄
    .replace(/\s*\|\s*/g, "\n");
const lines = (s) => plain(s).split("\n").map((l) => l.trim()).filter((l) => /[가-힣]/.test(l));
const strings = (v) => (typeof v === "string" ? [v] : v && typeof v === "object" ? Object.entries(v).flatMap(([k, x]) => (k === "code" ? [] : strings(x))) : []);

const files = process.argv.slice(2);
if (!files.length) throw new Error("파일을 적어 주세요. 예: node scripts/korean-prose.mjs ../88-react-state-effect/README.md");
for (const file of files) {
  const text = fs.readFileSync(file, "utf8");
  const found = file.endsWith(".json") ? strings(JSON.parse(text)).flatMap(lines) : lines(text);
  console.log(`${found.join("\n")}\n`);
}
