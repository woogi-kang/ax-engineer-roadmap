// "그 문서가 왜 검색돼요?" 시뮬레이션(lib/sim/doc-access.ts)의 권한표, 공개 규칙, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ACTS, AGAIN, BLANKS, COMPARE, FOLDERS, HIDDEN, LABELS, LINKS, MAX_MISS, MORNING, MOVED, NOTICE, PAPERS, PRACTICE, PRACTICE_MAX, START,
  folderIds, grade, handoff, look, ruleLines,
} = createRequire(import.meta.url)("../lib/sim/doc-access.ts");

const keys = Object.keys;
const make = (folders, rest) => ({ ...START, ...rest, folders: { ...START.folders, ...folders } });
/** 낱말로 거르고 보관함을 빼는 풀이 */
const WORDS = make({ hr: "group", old: "hide" }, { blank: "words", link: "quarter", moved: "month" });
/** 표시 없는 문서를 모두 세워 두는 풀이 */
const HOLD = make({ hr: "group" }, { blank: "hold", link: "quarter", moved: "month" });
/** 영업본부 공용의 링크를 끊고 급여 폴더를 좁히는 풀이 */
const NARROW = make({ hr: "group", pay: "group", sales: "group", old: "hide" }, { blank: "words", moved: "month" });
const brief = (r) => { const g = grade(HIDDEN, r); return [g.leaks, g.misses, g.pass]; };

const all = [];
const walk = (i, folders) => {
  if (i < folderIds.length) { for (const act of keys(ACTS)) walk(i + 1, { ...folders, [folderIds[i]]: act }); return; }
  for (const label of keys(LABELS)) for (const blank of keys(BLANKS)) for (const link of keys(LINKS)) for (const moved of keys(MOVED)) all.push({ folders, label, blank, link, moved });
};
walk(0, {});

test("권한표마다 신입 사원이 들어온 줄은 하나이고, 원인 네 가지가 모두 다르다", () => {
  assert.equal(PAPERS.length, 4);
  for (const p of PAPERS) assert.equal(p.grants.filter((g) => g.hit).length, 1, p.name);
  assert.equal(new Set(PAPERS.map((p) => p.cause)).size, 4);
  assert.ok(new Set(PAPERS.map((p) => p.grants.findIndex((g) => g.hit))).size > 1, "정답 줄의 자리가 모두 같다");
});

test("질문마다 필요한 문서나 막을 문서가 하나씩 있고, 처음에는 모두 보인다", () => {
  assert.equal(HIDDEN.length, 20);
  for (const a of [...PRACTICE, ...HIDDEN]) {
    assert.ok(Boolean(a.need) !== Boolean(a.bad), a.id);
    assert.ok(look(a.need ?? a.bad, a.who, START).seen, a.id);
  }
  assert.equal(HIDDEN.filter((a) => a.bad).length, 7);
  const texts = [...PRACTICE, ...HIDDEN].map((a) => a.text);
  assert.equal(new Set(texts).size, texts.length);
});

test("링크, 옛 권한, 그룹, 등급 규칙이 말한 대로 작동한다", () => {
  const link = (days) => ({ name: "", folder: "sales", label: "일반", link: days }), guest = { name: "", now: ["마케팅팀"] };
  for (const [rule, days] of [["year", 365], ["quarter", 90], ["month", 30]]) {
    assert.ok(look(link(days), guest, { ...START, link: rule }).seen);
    assert.ok(!look(link(days + 1), guest, { ...START, link: rule }).seen);
  }
  assert.ok(!look(link(1), guest, make({ sales: "group" })).seen, "그룹만으로 좁히면 링크로도 못 봐요");
  const plan = { name: "", folder: "proj", label: "일반" }, left = (days) => ({ name: "", now: ["연구소"], was: { group: "신제품 참여자", days } });
  assert.ok(look(plan, left(30), { ...START, moved: "month" }).seen);
  assert.ok(!look(plan, left(31), { ...START, moved: "month" }).seen);
  assert.ok(!look(plan, left(1), { ...START, moved: "now" }).seen);
  const boss = { name: "", now: ["인사기획팀"] }, secret = { name: "", folder: "hr", label: "대외비", words: true };
  assert.ok(look(secret, boss, { ...START, blank: "hold" }).seen, "표시 없는 문서 규칙은 표시 있는 문서를 건드리지 않아요");
  assert.ok(!look(secret, boss, { ...START, label: "hide" }).seen);
  assert.ok(!look({ ...secret, label: null }, boss, { ...START, blank: "words" }).seen);
  assert.ok(look({ ...secret, label: null, words: false }, boss, { ...START, blank: "words" }).seen);
});

test("처음 그대로, 표시만 믿기, 모두 좁히기, 모두 빼기는 떨어진다", () => {
  assert.deepEqual(COMPARE.map((c) => brief(c.r)), [[7, 0, false], [4, 4, false], [2, 5, false], [0, 13, false]]);
  // 표시만 믿으면 표시 없는 사본에서, 모두 빼면 업무에서 떨어져요.
  const label = grade(HIDDEN, COMPARE[1].r);
  assert.ok(label.rows.filter((x) => x.tone === "never").every((x) => x.ask.bad.label === null));
});

test("서로 다른 방법으로 통과할 수 있고, 연습도 함께 통과한다", () => {
  assert.deepEqual([WORDS, HOLD, NARROW].map(brief), [[0, 4, true], [0, 5, true], [0, 5, true]]);
  for (const r of [WORDS, HOLD, NARROW]) assert.ok(grade(PRACTICE, r, PRACTICE_MAX).pass);
});

test("모든 규칙 조합 가운데 통과는 드물고, 한 가지만 바꿔서는 통과하지 못한다", () => {
  const passed = all.filter((r) => grade(HIDDEN, r).pass);
  assert.equal(all.length, 52488);
  assert.equal(passed.length, 88);
  const changes = (r) => folderIds.filter((f) => r.folders[f] !== "open").length + ["label", "blank", "link", "moved"].filter((k) => r[k] !== "asis").length;
  assert.ok(Math.min(...passed.map(changes)) >= 4);
  assert.ok(passed.every((r) => r.folders.rule === "open"), "전 직원 규정을 막고도 통과한다");
  assert.equal(Math.min(...passed.map((r) => grade(HIDDEN, r).misses)), MAX_MISS - 1);
});

test("연습을 통과한 규칙도 숨긴 질문에서 떨어질 수 있다", () => {
  const r = make({ pay: "group" }, { blank: "words", link: "year", moved: "month" });
  assert.ok(grade(PRACTICE, r, PRACTICE_MAX).pass);
  assert.ok(!grade(HIDDEN, r).pass);
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const bad = grade(HIDDEN, START), good = grade(HIDDEN, WORDS);
  const a = handoff({ rules: WORDS, first: bad, last: good, attempts: 2, morning: "look", tries: 7, notice: "owner", again: "event" });
  assert.match(a, /첫 채점: 보이면 안 되는 문서 7건, 못 찾은 문서 0건/);
  assert.match(a, /마지막 채점: 보이면 안 되는 문서 0건, 못 찾은 문서 4건 \(2번째\) → 통과/);
  assert.match(a, /이미 본 문제/);
  assert.match(a, /검색에서만 뺀 폴더의 권한 고치기: 옛 자료 보관함/);
  assert.match(a, /- \[ \] 급여 폴더가 물려받은 영업본부 권한 끊기/);
  for (const t of ruleLines(WORDS)) assert.ok(a.includes(t));
  const b = handoff({ rules: START, first: bad, last: bad, attempts: 1, morning: "off", tries: 4, notice: "none", again: "undecided" });
  assert.match(b, /→ 미달/);
  assert.equal(b.match(/^- 보이면 안 되는데 보임/gm).length, 7);
  for (const t of [/- \[ \] 보이면 안 되는데 보인 문서 7건 막기/, /- \[ \] 이미 열린 문서를/, /- \[ \] 다음 점검 날짜/]) assert.match(b, t);
  const docs = keys(MORNING).flatMap((morning) => keys(NOTICE).flatMap((notice) => keys(AGAIN).map((again) => handoff({ rules: WORDS, first: good, last: good, attempts: 1, morning, tries: 4, notice, again }))));
  assert.equal(new Set(docs).size, 27);
  for (const d of [a, b, ...docs]) assert.doesNotMatch(d, /undefined|NaN|\[object/);
});

test("폴더 설명에 나온 그룹은 좁힌 뒤에도 남는다", () => {
  for (const f of folderIds) assert.ok(FOLDERS[f].opens === "all" || FOLDERS[f].only.every((g) => FOLDERS[f].opens.includes(g)), f);
});
