// 한국어 검토 기록(training/korean-reviews/*.json)을 확인해요.
//   node scripts/korean-review.mjs list             글마다 검토 기록이 있는지 보여 줘요
//   node scripts/korean-review.mjs check [기준]     기준과 견주어 한국어가 늘어난 글에 이번 기록이 있는지 봐요(기본값 HEAD^1)
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "../../..");
const RECORDS = "training/korean-reviews";
// 이보다 적게 늘었으면 오타나 링크를 고친 것으로 보고 기록을 받지 않아요.
export const MIN_ADDED = 200;
export const MIN_SAMPLES = 3;

const hangul = (text) => (text.match(/[가-힣]/g) ?? []).length;
const plain = (text) => text.replace(/\\(["'n])/g, "$1").replace(/\s+/g, " ").trim();

/** 사이트에 글로 보이는 원본인지 봐요. slides/와 배포용 HTML은 tools/에서 만들어지니 원본만 세요. */
export function isSiteText(file) {
  if (/\.test\.|\/CLAUDE\.md$|^training\/(tools|scope|audit|templates|korean-reviews)\//.test(file)) return false;
  return (
    /^training\/\d+-[^/]+\/(README\.md|quiz\.json|practice\.json|tools\/[^/]+\.(py|js))$/.test(file) ||
    /^training\/(extras|projects|updates)\/.+\.(md|json|py)$/.test(file) ||
    /^training\/site\/(content|app|components|lib)\/.+\.(md|mdx|json|ts|tsx)$/.test(file)
  );
}

export function covers(record, file) {
  return record.files.some((item) => file === item || file.startsWith(`${item.replace(/\/$/, "")}/`));
}

/** 기록 하나에서 잘못된 곳을 글로 돌려줘요. read는 레포 안의 파일을 읽는 함수예요. */
export function recordProblems(name, record, read) {
  const problems = [];
  const say = (text) => problems.push(`${name}: ${text}`);
  if (!Array.isArray(record.files) || record.files.length === 0) return [`${name}: files가 비어 있어요`];
  if (!record.reader || !record.writer) say("writer(쓴 사람)와 reader(읽은 사람)를 적어요");
  else if (record.reader === record.writer) say("글을 쓴 세션이 직접 읽었어요. 쓰지 않은 세션이 읽어요");
  if (!(record.read > 0)) say("read에 읽은 문장 수를 적어요");
  if (!(record.fixed >= 0)) say("fixed에 고친 문장 수를 적어요");
  const samples = record.samples ?? [];
  const need = Math.min(MIN_SAMPLES, record.fixed ?? MIN_SAMPLES);
  if (samples.length < need) say(`samples에 고친 문장을 ${need}개 넘게 적어요(지금 ${samples.length}개)`);
  for (const { file, before, after } of samples) {
    if (!file || !before || !after) { say("samples에는 file, before, after가 모두 있어야 해요"); continue; }
    if (!covers(record, file)) { say(`${file}은 files에 없는 글이에요`); continue; }
    const text = read(file);
    if (text === null) { say(`${file}이 없어요`); continue; }
    if (!plain(text).includes(plain(after))) say(`고친 문장이 ${file}에 없어요: ${after.slice(0, 40)}`);
    if (plain(text).includes(plain(before))) say(`고치기 전 문장이 ${file}에 그대로 있어요: ${before.slice(0, 40)}`);
  }
  return problems;
}

/** added는 {파일: 늘어난 한글 글자 수}, records는 이번에 더하거나 고친 기록이에요. */
export function missingFiles(added, records) {
  return Object.entries(added)
    .filter(([file, count]) => isSiteText(file) && count >= MIN_ADDED && !records.some((record) => covers(record, file)))
    .map(([file, count]) => `${file} (한글 ${count}자 늘어남)`);
}

const git = (...args) => execFileSync("git", ["-c", "core.quotePath=false", "-C", ROOT, ...args], { encoding: "utf8", maxBuffer: 1 << 29 });
const readText = (file) => (existsSync(join(ROOT, file)) ? readFileSync(join(ROOT, file), "utf8") : null);

function allRecords() {
  const folder = join(ROOT, RECORDS);
  return readdirSync(folder).filter((name) => name.endsWith(".json")).sort()
    .map((name) => ({ name, ...JSON.parse(readFileSync(join(folder, name), "utf8")) }));
}

function check(base) {
  const added = {};
  let file = null;
  for (const line of git("diff", "--unified=0", "--no-color", "--no-renames", base, "HEAD").split("\n")) {
    if (line.startsWith("diff --git ")) file = null;
    else if (file === null && line.startsWith("+++ b/")) file = line.slice(6);
    else if (file !== null && line.startsWith("+")) added[file] = (added[file] ?? 0) + hangul(line);
  }
  const changed = new Set(git("diff", "--name-only", "--diff-filter=d", base, "HEAD", "--", RECORDS).split("\n"));
  const records = allRecords().filter(({ name }) => changed.has(`${RECORDS}/${name}`));
  const problems = records.flatMap((record) => recordProblems(record.name, record, readText));
  const missing = missingFiles(added, records.filter((record) => Array.isArray(record.files)));
  if (missing.length) problems.push(`검토 기록이 없는 글:\n  ${missing.join("\n  ")}`);
  if (problems.length) {
    console.error(`${problems.join("\n")}\n\n쓰는 법: training/COURSE-WORKFLOW.md의 "한국어 검토"`);
    process.exit(1);
  }
  console.log(`한국어 검토 기록 ${records.length}개를 확인했어요.`);
}

function list() {
  const records = allRecords();
  const files = git("ls-files", "training").split("\n").filter(isSiteText).filter((file) => hangul(readText(file) ?? "") >= MIN_ADDED);
  const groups = new Map();
  for (const file of files) {
    const key = /^training\/(\d+-[^/]+|(?:extras|projects|updates)\/[^/]+)/.exec(file)?.[0] ?? file;
    const group = groups.get(key) ?? { all: 0, done: 0 };
    group.all += 1;
    if (records.some((record) => covers(record, file))) group.done += 1;
    groups.set(key, group);
  }
  const count = { 있음: 0, 일부: 0, 없음: 0 };
  for (const [key, { all, done }] of groups) {
    const state = done === all ? "있음" : done ? "일부" : "없음";
    count[state] += 1;
    console.log(`${state}\t${key}`);
  }
  console.log(`\n검토 기록 있음 ${count.있음} · 일부 ${count.일부} · 없음 ${count.없음}`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [mode, base = "HEAD^1"] = process.argv.slice(2);
  if (mode === "check") check(base);
  else if (mode === "list") list();
  else { console.error("list 또는 check를 적어요"); process.exit(2); }
}
