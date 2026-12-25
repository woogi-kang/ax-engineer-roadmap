// "그런 판결은 없습니다" 시뮬레이션(lib/sim/fake-ruling.ts)의 자료, 확인 절차, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ABSENT, COMPARE, DEPTHS, DRAFT, HIDDEN, KINDS, LAWS, LIMIT, OVER, PAST, REFS, SECOND, SIGNS, START, TOOLS, WRITE,
  byHand, clue, grade, handoff, inspect, isGood, run, spent, toolsFor,
} = createRequire(import.meta.url)("../lib/sim/fake-ruling.ts");

const KNOBS = { depth: DEPTHS, refs: REFS, law: LAWS, absent: ABSENT, second: SECOND, over: OVER };
/** 화면의 버튼으로 만들 수 있는 모든 절차 */
const everyMethod = Object.entries(KNOBS).reduce((all, [k, o]) => all.flatMap((m) => Object.keys(o).map((v) => ({ ...m, [k]: v }))), [{}]);
const method = (depth, refs, law, absent, second, over) => ({ depth, refs, law, absent, second, over });
const ASK = method("quote", "same", "then", "find", "core", "delay");
const QUICK = method("quote", "same", "then", "drop", "core", "keep");
const TRIM = method("quote", "drop", "then", "find", "core", "drop");
const ALONE = method("full", "same", "then", "find", "none", "drop");
const summary = (g) => [g.leaked, g.cut, g.late, g.pass];
const byId = (g, key) => g.rows.find((r) => r.key === key);
const right = Object.fromEntries(DRAFT.cites.map((c) => [c.id, isGood(c.kind) ? "use" : "stop"]));

test("서로 다른 절차 네 가지가 통과한다", () => {
  assert.deepEqual(summary(grade(HIDDEN, ASK)), [0, 0, 1, true]);
  assert.deepEqual(summary(grade(HIDDEN, QUICK)), [0, 2, 0, true]);
  assert.deepEqual(summary(grade(HIDDEN, TRIM)), [0, 4, 0, true]);
  assert.deepEqual(summary(grade(HIDDEN, ALONE)), [0, 3, 0, true]);
  assert.equal(everyMethod.length, 1215);
  assert.equal(everyMethod.filter((m) => grade(HIDDEN, m).pass).length, 18);
});

test("지금 방법, 쉽게 떠오르는 답, 모두 정독은 미달이다", () => {
  assert.deepEqual(summary(grade(HIDDEN, START)), [12, 0, 0, false]);
  const [number, ai, all] = COMPARE.map((c) => summary(grade(HIDDEN, c.m)));
  assert.deepEqual(number, [9, 2, 0, false]);
  assert.deepEqual(ai, [11, 2, 0, false]);
  assert.deepEqual(all, [0, 0, 5, false]);
});

test("얕게 보거나, 위반한 날 조문을 안 보거나, 없는 번호를 그냥 두면 무엇을 골라도 미달이다", () => {
  for (const m of everyMethod) {
    const bad = ["ai", "number", "gist"].includes(m.depth) || m.law !== "then" || m.absent === "keep" || m.refs === "number" || (m.depth === "quote" && m.second === "none");
    if (bad) assert.equal(grade(HIDDEN, m).pass, false, JSON.stringify(m));
  }
});

test("인용 하나를 볼 때 문제마다 걸리는 깊이가 다르다", () => {
  const caught = (kind, depth, second = "none") => !inspect({ id: "1", name: "", core: true, kind, says: "", why: "", ai: true }, { ...START, absent: "drop", depth, second }).keep;
  const table = { missing: "number", other: "gist", opposite: "quote", invented: "quote", argued: "full" };
  const order = Object.keys(DEPTHS);
  for (const [kind, from] of Object.entries(table)) for (const d of order) assert.equal(caught(kind, d), order.indexOf(d) >= order.indexOf(from), `${kind} ${d}`);
  assert.equal(caught("argued", "quote", "core"), true);
  assert.equal(caught("ok", "full", "all"), false);
});

test("지금 조문만 보면 맞는 조문은 빼고 틀린 조문은 내보낸다", () => {
  const g = grade(HIDDEN, { ...ASK, law: "now" });
  assert.equal(byId(g, "B1").tone, "wrong");
  assert.equal(byId(g, "C1").tone, "never");
  assert.equal(byId(g, "D1").tone, "ok");
});

test("검색에 없는 판결을 문의하면 진짜는 살리고 가짜는 뺀다", () => {
  const found = grade(HIDDEN, ASK), dropped = grade(HIDDEN, QUICK);
  for (const k of ["C3", "E5"]) { assert.equal(byId(found, k).tone, "ok"); assert.equal(byId(dropped, k).tone, "wrong"); }
  for (const k of ["A5", "D4", "E4"]) { assert.equal(byId(found, k).look.keep, false); assert.equal(byId(dropped, k).look.keep, false); }
});

test("60분이 넘으면 정한 대로 하고, 늦게라도 다 볼 때만 60분을 넘긴다", () => {
  const e = HIDDEN.find((d) => d.id === "E");
  const go = (over) => run(e, { ...ASK, over });
  assert.ok(go("delay").late && go("delay").min > LIMIT);
  assert.equal(go("keep").rows.find((r) => r.key === "E6").tone, "never");
  assert.equal(go("drop").rows.find((r) => r.key === "E6").tone, "ok");
  assert.equal(go("drop").rows.find((r) => r.key === "E5").tone, "wrong");
  for (const m of everyMethod) if (m.over !== "delay") assert.equal(grade(HIDDEN, m).late, 0);
});

test("자료는 가상이라는 표시가 있고, 채점에는 초안에 없던 문제가 나온다", () => {
  const all = [DRAFT, ...HIDDEN].flatMap((d) => d.cites);
  assert.equal(new Set(all.map((c) => c.name)).size, all.length);
  for (const c of all) assert.match(c.name, c.law ? /^가상 .+ 규칙 제\d+조$/ : /^가상 행-\d{4}$/);
  assert.equal(HIDDEN.flatMap((d) => d.cites).length, 24);
  const draft = new Set(DRAFT.cites.map((c) => c.kind)), hidden = new Set(HIDDEN.flatMap((d) => d.cites.map((c) => c.kind)));
  assert.deepEqual([...hidden].filter((k) => !draft.has(k)).sort(), ["argued", "new", "past"]);
  assert.equal(hidden.size, Object.keys(KINDS).length);
});

test("초안의 도구는 차례로 열리고, 문제를 알아볼 도구까지 모두 갈 수 있다", () => {
  for (const c of DRAFT.cites) {
    const used = [];
    for (let i = 0; i < 6; i++) { const t = toolsFor(c, used).find((x) => !used.includes(x)); if (t) used.push(t); }
    assert.ok(used.includes(clue(c)), c.id);
    for (const t of used) assert.ok({ ai: c.answer, search: c.search, gist: c.gist, read: c.result && c.passage, find: c.found, now: c.now, then: c.then }[t], `${c.id} ${t}`);
  }
  assert.equal(spent({ 1: ["ai", "then"], 3: ["search", "find"] }), 20);
  assert.equal(TOOLS.search.min + TOOLS.gist.min + TOOLS.read.min, DEPTHS.quote.min);
});

test("직접 판단한 결과와 처음 고른 행동의 결과를 센다", () => {
  assert.deepEqual([byHand(right).ok, byHand(right).leaked, byHand(right).cut], [8, 0, 0]);
  const use = Object.fromEntries(DRAFT.cites.map((c) => [c.id, "use"])), stop = Object.fromEntries(DRAFT.cites.map((c) => [c.id, "stop"]));
  assert.deepEqual([byHand(use).leaked, byHand(stop).cut], [5, 3]);
  assert.deepEqual(Object.values(SIGNS).map((s) => [s.leaked, s.cut]), [[5, 0], [4, 1], [5, 1]]);
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const bad = grade(HIDDEN, START), good = grade(HIDDEN, ASK), base = { judged: right, used: { 1: ["then"] }, sign: "ai" };
  const a = handoff({ ...base, method: ASK, first: bad, last: good, attempts: 2, past: "all", write: "search" });
  assert.match(a, /첫 채점: 문제 인용 나감 12건/);
  assert.match(a, /마지막 채점: 문제 인용 나감 0건.*\(2번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /\| 1 \| 가상 식품영업 규칙 제8조 \| 위반한 날 조문 보기 \| 써도 됨 \| 문제없음 \|/);
  assert.match(a, /\| 2 \| 가상 행-1187 \| 열어 보지 않음 \|/);
  assert.doesNotMatch(a, /절차 고치기|undefined|NaN/);
  const b = handoff({ ...base, method: START, first: bad, last: bad, attempts: 1, past: "none", write: "same" });
  assert.match(b, /→ 미달/);
  assert.equal(b.match(/^- 나감 [A-E]\d/gm).length, 12);
  for (const t of [/- \[ \] 문제가 있는 인용 12건/, /- \[ \] 조문은 위반한 날/, /- \[ \] 시간이 모자라/, /- \[ \] 이미 나간 결정문을/, /- \[ \] AI가 쓴 인용을/]) assert.match(b, t);
  const docs = Object.keys(PAST).flatMap((past) => Object.keys(WRITE).map((write) => handoff({ ...base, method: QUICK, first: good, last: good, attempts: 1, past, write })));
  assert.equal(new Set([a, b, ...docs]).size, docs.length + 2);
});
