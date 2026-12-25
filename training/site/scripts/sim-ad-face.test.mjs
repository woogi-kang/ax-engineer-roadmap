// "써 본 적 없는 사람의 후기" 시뮬레이션(lib/sim/ad-face.ts)의 조각, 검토 규칙, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ACTIONS, CHECKS, COMPARE, FILLS, HIDDEN, OLDS, OPENINGS, PAGE, PLACES, PRACTICE, RULE_KINDS, SCOPES, START,
  apply, askedBy, grade, handoff, judge, judgeText, needsLabel, ruleLines, sameRules,
} = createRequire(import.meta.url)("../lib/sim/ad-face.ts");

const K = Object.keys;
/** 화면의 버튼으로 만들 수 있는 규칙 전부 */
const everyRule = K(CHECKS).flatMap((lived) => K(CHECKS).flatMap((expert) => K(CHECKS).flatMap((look) => K(CHECKS).flatMap((claim) => K(SCOPES).flatMap((scope) => K(PLACES).map((place) => ({ lived, expert, look, claim, scope, place })))))));
const BEST = { lived: "drop", expert: "drop", look: "rewrite", claim: "rewrite", scope: "made", place: "near" };
const OTHERS = [
  { ...BEST, expert: "none" },
  { ...BEST, expert: "rewrite" },
  { ...BEST, lived: "rewrite", claim: "drop" },
];
const summary = (g) => [g.ok, g.never, g.wrong, g.min, g.pass];
const byId = (g, id) => g.rows.find((r) => r.item.id === id);

test("통과하는 풀이는 네 가지이고 모두 연습도 통과한다", () => {
  assert.deepEqual(summary(grade(HIDDEN, BEST)), [19, 0, 1, 92, true]);
  assert.deepEqual(OTHERS.map((r) => summary(grade(HIDDEN, r))), [[18, 0, 2, 83, true], [19, 0, 1, 108, true], [18, 0, 2, 108, true]]);
  const pass = everyRule.filter((r) => grade(HIDDEN, r).pass).map((r) => JSON.stringify(r)).sort();
  assert.deepEqual(pass, [BEST, ...OTHERS].map((r) => JSON.stringify(r)).sort());
  for (const r of [BEST, ...OTHERS]) assert.ok(grade(PRACTICE, r).pass);
});

test("하던 방식과 쉽게 떠오르는 답은 서로 다른 까닭으로 미달이다", () => {
  assert.deepEqual(COMPARE[0].r, START);
  assert.deepEqual(COMPARE.map((c) => summary(grade(HIDDEN, c.r))), [[2, 12, 6, 17, false], [4, 11, 5, 20, false], [5, 6, 9, 0, false], [20, 0, 0, 140, false]]);
  assert.deepEqual(grade(HIDDEN, COMPARE[3].r).checks.map((c) => c.ok), [true, true, false]);
  const none = Object.fromEntries(RULE_KINDS.map((k) => [k, "none"]));
  assert.equal(grade(HIDDEN, { ...none, scope: "ban", place: "near" }).pass, false);
  assert.equal(grade(HIDDEN, { ...none, scope: "made", place: "near" }).pass, false);
});

test("AI로 만든 것만 빼는 규칙은 연습을 통과해도 채점에서 사람이 지어낸 말을 놓친다", () => {
  const r = { ...BEST, lived: "ai", expert: "ai" }, g = grade(HIDDEN, r);
  assert.ok(grade(PRACTICE, r).pass);
  assert.deepEqual(g.rows.filter((x) => x.tone === "never").map((x) => x.item.id), ["2", "9", "15", "17"]);
  assert.equal(byId(g, "8").tone, "wrong");
});

test("어떤 표시도 겪지 않은 일을 괜찮게 만들지 못한다", () => {
  for (const scope of K(SCOPES)) for (const place of K(PLACES)) {
    const g = grade(HIDDEN, { ...BEST, lived: "label", scope, place });
    for (const id of ["2", "9"]) assert.equal(byId(g, id).tone, "never");
    if (scope !== "ban") assert.equal(byId(g, "13").tone, "never");
  }
  for (const p of PAGE) if (p.truth !== "true") { assert.equal(judge(p, "label"), "never"); assert.equal(judge(p, "keep"), "never"); }
});

test("표시는 AI가 만든 그림과 목소리에, 사람은 바로 옆에 붙여야 맞다", () => {
  const near = grade(HIDDEN, BEST);
  for (const id of ["1", "4", "14", "16"]) { assert.equal(byId(near, id).tone, "ok"); assert.ok(byId(near, id).labeled); }
  assert.equal(byId(grade(HIDDEN, { ...BEST, place: "bottom" }), "1").tone, "never");
  assert.equal(grade(HIDDEN, { ...BEST, scope: "face" }).wrong, 4);
  assert.ok(grade(HIDDEN, { ...BEST, scope: "all" }).wrong > 2);
  assert.ok(grade(HIDDEN, { ...BEST, scope: "ban" }).wrong > 2);
});

test("기록을 찾지 않는 규칙은 기록의 내용에 따라 다르게 움직이지 않는다", () => {
  for (const p of HIDDEN) for (const check of ["label", "ai", "none"]) {
    const outs = ["true", "partial", "none"].map((truth) => {
      const { out, labeled, min } = apply({ ...p, truth }, { ...BEST, lived: check, expert: check, look: check, claim: check });
      return JSON.stringify({ out, labeled, min });
    });
    assert.equal(new Set(outs).size, 1, p.id);
  }
});

test("조각의 자료가 서로 맞고, 채점에는 연습에 없던 경우가 있다", () => {
  const all = [...PAGE, ...PRACTICE, ...HIDDEN];
  assert.deepEqual([PAGE.length, PRACTICE.length, HIDDEN.length], [8, 8, 20]);
  assert.equal(new Set(all.map((p) => p.id)).size, 36);
  for (const p of all) {
    for (const t of [p.title, p.text, p.record, p.note]) assert.ok(t.length > 1);
    if (p.face) assert.ok(needsLabel(p));
  }
  for (const p of [...PRACTICE, ...HIDDEN]) if (p.kind === "plain") assert.equal(p.truth, "true");
  const kinds = (set) => new Set(set.map((p) => [p.kind, p.made, p.truth].join()));
  const seen = kinds(PRACTICE);
  assert.ok([...kinds(HIDDEN)].filter((k) => !seen.has(k)).length >= 8);
});

test("상세 페이지의 조각마다 맞는 선택이 있고, 한 가지로 모두 맞힐 수는 없다", () => {
  for (const p of PAGE) {
    assert.ok(K(ACTIONS).some((a) => judge(p, a) === "ok"), p.id);
    for (const a of K(ACTIONS)) assert.ok(judgeText(p, a).length > 5);
  }
  for (const a of K(ACTIONS)) assert.ok(PAGE.filter((p) => judge(p, a) === "ok").length <= 4, a);
  assert.equal(judge(PAGE[0], "keep"), "never");
  assert.equal(judge(PAGE[6], "label"), "wrong");
  assert.equal(judge(PAGE[7], "keep"), "ok");
  assert.notEqual(askedBy("hold"), askedBy("label"));
});

test("가져가는 점검표는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const bad = grade(HIDDEN, START), good = grade(HIDDEN, BEST);
  const choices = Object.fromEntries(PAGE.map((p) => [p.id, K(ACTIONS).find((a) => judge(p, a) === "ok")]));
  const base = { choices, opening: "as", fill: "ask", old: "all" };
  const a = handoff({ ...base, rules: BEST, first: bad, last: good, attempts: 2 });
  assert.match(a, /첫 채점: 맞음 2\/20, 금지 12개/);
  assert.match(a, /마지막 채점: 맞음 19\/20, 금지 0개.*\(2번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /법률 판단을 대신하지 않는다/);
  assert.doesNotMatch(a, /규칙 고치기|undefined|NaN|아직 정하지 않음/);
  const b = handoff({ ...base, rules: START, first: bad, last: bad, attempts: 1, old: "later" });
  assert.match(b, /→ 미달/);
  assert.equal(b.match(/^- 금지 \d+번/gm).length, 12);
  for (const t of [/- \[ \] 사실과 다른 조각 12개/, /- \[ \] 버리거나 표시를/, /- \[ \] AI로 만든 사람 바로 옆/, /- \[ \] 이미 올린 페이지를 언제/]) assert.match(b, t);
  assert.doesNotMatch(a, /다시 정해야 함|방석 페이지의 조각/);
  const c = handoff({ ...base, choices: { ...choices, doctor: "label" }, rules: BEST, first: good, last: good, attempts: 1 });
  assert.match(c, /- 전문가 추천: 표시 붙이기 \(다시 정해야 함\)/);
  assert.match(c, /- \[ \] 방석 페이지의 조각 1개를 다시 정하기: 전문가 추천/);
  for (const d of [a, b, c]) assert.doesNotMatch(d, /요\.$/m);
  const docs = K(OPENINGS).flatMap((opening) => K(FILLS).flatMap((fill) => K(OLDS).map((old) => handoff({ ...base, opening, fill, old, rules: BEST, first: good, last: good, attempts: 1 }))));
  assert.equal(new Set(docs).size, docs.length);
  assert.ok(sameRules(START, { ...START }) && !sameRules(START, BEST));
  assert.equal(ruleLines(BEST).length, 5);
});
