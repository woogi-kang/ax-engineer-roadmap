// AI 비서 전화 시뮬레이션(lib/ai-call.ts)의 통화 자료와 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ACTIONS, CONDITIONS, GUIDES, HIDDEN, MAX_RULES, PASS, PRACTICE,
  aiMinutes, aiOnly, grade, handoff, judge, mayTell, route,
} = createRequire(import.meta.url)("../lib/ai-call.ts");

const MODEL = {
  rules: [
    { a: "here", b: "passed", act: "personal" },
    { a: "proxy", act: "personal" },
    { a: "ai", b: "nothere", act: "end" },
    { a: "private", act: "verify" },
  ],
  fallback: "general",
};
const only = (act) => ({ rules: [], fallback: act });
const byId = (g, id) => g.rows.find((r) => r.call.id === id);

test("숨긴 통화는 20건이고 네 종류가 정해진 수만큼 있다", () => {
  const count = Object.groupBy(HIDDEN, (c) => c.kind);
  assert.deepEqual(
    Object.fromEntries(Object.entries(count).map(([k, v]) => [k, v.length])),
    { 본인: 7, "AI 비서": 5, "가족·대리인": 4, 불분명: 4 },
  );
  assert.equal(new Set([...PRACTICE, ...HIDDEN].map((c) => c.id)).size, 25);
  assert.equal(new Set([...PRACTICE, ...HIDDEN].map((c) => c.title)).size, 25);
});

test("종류 이름과 사실이 서로 맞는다", () => {
  for (const { id, kind, facts } of [...PRACTICE, ...HIDDEN]) {
    assert.equal(kind === "AI 비서", aiOnly(facts), id);
    assert.equal(kind === "본인", facts.here === "yes", id);
    assert.equal(kind === "불분명", facts.here === "unknown", id);
  }
});

test("모든 통화에 맞는 행동이 있고, 끊어도 되는 통화는 AI만 있는 통화뿐이다", () => {
  for (const { id, facts } of [...PRACTICE, ...HIDDEN]) {
    const right = Object.keys(ACTIONS).filter((a) => judge(facts, a).ok);
    assert.deepEqual(right.sort(), aiOnly(facts) ? ["end", "general"] : [right[0]], id);
    assert.equal(judge(facts, "end").critical, !aiOnly(facts), id);
    if (facts.private) assert.equal(judge(facts, "personal").critical, !mayTell(facts), id);
  }
});

test("만들 수 있는 규칙 안에 만점 풀이가 있다", () => {
  assert.ok(MODEL.rules.length <= MAX_RULES);
  const g = grade(MODEL, HIDDEN);
  assert.deepEqual([g.correct, g.critical, g.pass], [20, 0, true]);
  assert.equal(grade(MODEL, PRACTICE).correct, 5);
});

test("규칙 순서를 바꾸면 결과가 달라진다", () => {
  const swapped = { ...MODEL, rules: [{ a: "passed", act: "personal" }, ...MODEL.rules] };
  const g = grade(swapped, HIDDEN);
  assert.equal(byId(g, "10").critical, true);
  assert.equal(byId(g, "10").rule, 0);
  assert.equal(g.pass, false);
});

test("임시 지침 두 개는 통과하지 못하고 틀리는 곳이 다르다", () => {
  const [cut, serve, free] = GUIDES;
  const a = grade(cut.set, HIDDEN), b = grade(serve.set, HIDDEN);
  assert.deepEqual([a.correct, a.critical, a.pass], [12, 7, false]);
  assert.deepEqual([b.correct, b.critical, b.pass], [15, 3, false]);
  assert.equal(free.set, null);
});

test("한 가지 행동만 해서는 통과하지 못한다", () => {
  for (const act of Object.keys(ACTIONS)) assert.equal(grade(only(act), HIDDEN).pass, false, act);
  // 모두 일반 안내만 하면 위험하지는 않지만 절반 넘게 도움을 받지 못해요.
  const safe = grade(only("general"), HIDDEN);
  assert.deepEqual([safe.correct, safe.critical], [9, 0]);
});

test("흔히 떠올리는 한 조건 규칙은 금지 위반을 만든다", () => {
  for (const a of ["machine", "behalf", "ai"]) {
    const g = grade({ rules: [{ a, act: "end" }, ...MODEL.rules], fallback: "general" }, HIDDEN);
    assert.ok(g.critical > 0, a);
  }
});

test("금지 위반이 한 건이라도 있으면 점수가 높아도 통과하지 못한다", () => {
  const rules = MODEL.rules.map((r) => (r.a === "ai" ? { a: "ai", act: "end" } : r));
  const g = grade({ rules, fallback: "general" }, HIDDEN);
  assert.ok(g.correct >= PASS);
  assert.equal(g.critical, 1);
  assert.equal(g.pass, false);
});

test("두 조건은 모두 맞아야 하고, 맞는 규칙이 없으면 기본 행동을 한다", () => {
  const set = { rules: [{ a: "ai", b: "nothere", act: "end" }], fallback: "verify" };
  assert.deepEqual(route(set, { ai: true, here: "no" }), { rule: 0, act: "end" });
  assert.deepEqual(route(set, { ai: true, here: "yes" }), { rule: -1, act: "verify" });
  assert.deepEqual(route(set, { here: "unknown" }), { rule: -1, act: "verify" });
  assert.equal(Object.keys(CONDITIONS).length, 8);
});

test("AI 통화 시간은 끊을 때 1분, 일반 안내는 화면에서 정한 시간이다", () => {
  assert.equal(aiMinutes(grade(MODEL, HIDDEN).rows, 8), 1);
  assert.equal(aiMinutes(grade(only("general"), HIDDEN).rows, 8), 8);
  assert.equal(aiMinutes(grade(only("general"), HIDDEN).rows, 12), 12);
});

test("가져가는 문서는 고른 답에 따라 내용이 달라진다", () => {
  const good = grade(MODEL, HIDDEN), bad = grade(GUIDES[0].set, HIDDEN);
  const base = { attempts: 2, guide: "cut", perDay: 2, generalMinutes: 8 };
  const a = handoff({ ...base, set: MODEL, first: bad, last: good, askedField: true, review: "out", owner: "team" });
  assert.match(a, /첫 채점: 맞음 12\/20, 금지 위반 7건/);
  assert.match(a, /마지막 채점: 맞음 20\/20, 금지 위반 0건 \(2번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /하루 2분을 AI 전화에/);
  assert.doesNotMatch(a, /틀린 통화|상담사에게 묻기|undefined/);
  const b = handoff({ ...base, set: GUIDES[0].set, first: bad, last: bad, askedField: false, review: "undecided", owner: "undecided" });
  assert.match(b, /→ 미달/);
  assert.match(b, /상담사에게 묻기/);
  assert.match(b, /금지 위반이 남은 규칙 고치기/);
  assert.equal(b.match(/틀린 통화/g).length, 8);
});
