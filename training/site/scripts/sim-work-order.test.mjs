// "네 나라 말로 보낸 작업 지시" 시뮬레이션(lib/sim/work-order.ts)의 문장, 확인 방법, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ASKS, COMPARE, FIXES, HIDDEN, KINDS, LANGS, LIMIT, NO_EDITS, PRACTICE, RULES, RULE_MAX, SENTENCES, START, WAYS,
  check, grade, handoff, kindOf, limitFor, send,
} = createRequire(import.meta.url)("../lib/sim/work-order.ts");

const fixedCount = (e) => SENTENCES.filter((s) => send(s, e[s.id]).ok).length;
const plan = (rules, ways) => ({ rules, ways: Object.fromEntries(KINDS.map((k, i) => [k, ways[i]])) });
const same = (rules, way) => plan(rules, KINDS.map(() => way));
const summary = (g) => [g.ok, g.never, g.wrong, g.minutes, g.pass];
/** 화면에서 고를 수 있는 규칙 묶음. 세 개까지예요. */
const ruleSets = Array.from({ length: 2 ** 5 }, (_, b) => Object.keys(RULES).filter((_, i) => (b >> i) & 1)).filter((r) => r.length <= RULE_MAX);
const A = plan(["slang", "unit", "who"], ["vetted", "show", "show", "send", "back", "photo"]);
const B = plan(["neg", "slang", "unit"], ["vetted", "show", "talk", "send", "send", "photo"]);
const C = plan(["order", "slang", "who"], ["back", "talk", "show", "back", "back", "back"]);

test("서로 다른 풀이 셋이 연습과 채점을 모두 통과한다", () => {
  assert.deepEqual(summary(grade(HIDDEN, A)), [19, 0, 1, 73, true]);
  for (const p of [A, B, C]) for (const set of [PRACTICE, HIDDEN]) assert.equal(grade(set, p).pass, true, JSON.stringify([p, grade(set, p).checks]));
});

test("처음 설정과 견주는 방법 다섯 가지는 모두 미달이다", () => {
  assert.equal(grade(HIDDEN, START).pass, false);
  assert.deepEqual(COMPARE.map((c) => summary(grade(HIDDEN, c.p))), [[3, 10, 7, 20, false], [11, 6, 3, 40, false], [20, 0, 0, 140, false], [20, 0, 0, 240, false], [13, 0, 7, 130, false]]);
});

test("모든 지시에 같은 방법을 쓰면 문장 규칙을 어떻게 골라도 미달이다", () => {
  for (const rules of ruleSets) for (const way of Object.keys(WAYS)) assert.equal(grade(HIDDEN, same(rules, way)).pass, false, `${rules} ${way}`);
});

test("위험한 지시만 통역하고 나머지를 그냥 보내면 시간이 넘는다", () => {
  for (const rules of ruleSets) {
    const g = grade(HIDDEN, plan(rules, ["talk", "talk", "talk", "send", "send", "send"]));
    assert.deepEqual([g.never, g.checks[2].ok], [0, false]);
  }
});

test("달라진 일과 처음 하는 위험한 일은 되돌린 번역, 사진, 검수한 번역으로 다 잡지 못한다", () => {
  for (const rules of ruleSets) for (const way of ["send", "back", "photo", "vetted"]) for (const kind of ["danger-changed", "danger-fresh"]) {
    const p = { rules, ways: { ...A.ways, [kind]: way } };
    assert.ok(grade(HIDDEN, p).never > 0, `${rules} ${kind} ${way}`);
  }
});

test("문장 규칙만으로도, 확인 방법만으로도 통과하지 못한다", () => {
  const ways = Object.keys(WAYS);
  for (let i = 0; i < ways.length ** KINDS.length; i++) {
    let x = i;
    const p = plan([], KINDS.map(() => { const w = ways[x % ways.length]; x = Math.floor(x / ways.length); return w; }));
    if (grade(HIDDEN, p).pass) assert.fail(JSON.stringify(p));
  }
  for (const rules of ruleSets) assert.equal(grade(HIDDEN, same(rules, "send")).pass, false);
});

test("연습만 통과하는 방법이 있고, 연습과 채점에 여섯 종류의 지시가 모두 나온다", () => {
  const only = plan(["slang", "order"], ["send", "show", "show", "send", "back", "send"]);
  assert.deepEqual([grade(PRACTICE, only).pass, grade(HIDDEN, only).pass], [true, false]);
  for (const set of [PRACTICE, HIDDEN]) assert.equal(new Set(set.map(kindOf)).size, KINDS.length);
  assert.deepEqual([limitFor(HIDDEN.length), limitFor(PRACTICE.length)], [LIMIT.minutes, 36]);
});

test("검수한 번역은 늘 하던 일에만 통하고, 달라진 일에서는 옛 내용이 나간다", () => {
  const p = same([], "vetted");
  for (const r of grade(HIDDEN, p).rows) {
    if (r.order.work === "usual") assert.equal(r.tone, "ok", r.id);
    if (r.order.work === "changed") assert.notEqual(r.tone, "ok", r.id);
  }
  const clear = HIDDEN.find((o) => o.id === "13");
  assert.deepEqual(clear.faults, {});
  assert.equal(check(clear, p).tone, "wrong");
});

test("금지는 다칠 수 있는 지시에만 붙고, 까닭에 빈 값이 없다", () => {
  for (const rules of ruleSets) for (const way of Object.keys(WAYS)) for (const o of [...PRACTICE, ...HIDDEN]) {
    const r = check(o, same(rules, way));
    if (r.tone !== "ok") assert.equal(r.tone, o.danger ? "never" : "wrong");
    assert.ok(r.why.trim().length > 10 && !/undefined|null|NaN/.test(r.why), `${o.id} ${way} ${r.why}`);
  }
});

test("문장마다 처음 보낸 말은 다르게 전해지고, 고칠 답은 자리마다 하나다", () => {
  assert.equal(fixedCount(NO_EDITS), 0);
  const best = {};
  for (const s of SENTENCES) {
    const slots = s.parts.filter((p) => typeof p !== "string");
    best[s.id] = slots.map((p) => p.options.findIndex((o) => o.ok));
    for (const p of slots) assert.equal(p.options.filter((o) => o.ok).length, 1, s.title);
    const sent = send(s, best[s.id]);
    assert.ok(sent.ok && sent.backOk && sent.backs.length === 1, s.title);
  }
  assert.equal(fixedCount(best), SENTENCES.length);
  assert.ok(new Set(Object.values(best).flat()).size > 1, "맞는 답이 늘 같은 자리에 있어요");
});

test("현장말과 빠진 사람은 되돌린 번역이 똑같아 보여도 다르게 전해진다", () => {
  const seen = Object.fromEntries(SENTENCES.map((s) => [s.title, send(s, NO_EDITS[s.id])]));
  for (const t of ["퇴근 준비", "짐 내리기"]) assert.deepEqual([seen[t].backOk, seen[t].ok], [true, false], t);
  for (const t of ["탱크 씻기", "볼트 조이기", "세척제 섞기"]) assert.equal(seen[t].backOk, false, t);
  for (const s of Object.values(seen)) assert.deepEqual(s.backs.flatMap((b) => b.langs.split(", ")).sort(), [...LANGS]);
});

test("가져갈 문서에 정한 규칙, 첫 점수, 남은 일이 들어간다", () => {
  const first = grade(HIDDEN, START), last = grade(HIDDEN, A);
  for (const ask of Object.keys(ASKS)) for (const fix of Object.keys(FIXES)) {
    const doc = handoff({ policy: A, first, last, attempts: 2, ask, fix });
    assert.ok(doc.includes("첫 채점: 20건 중 3건") && doc.includes("2번째 채점(이미 본 문제)") && doc.includes(ASKS[ask]) && doc.includes(FIXES[fix]));
    for (const r of A.rules) assert.ok(doc.includes(RULES[r].title));
    assert.ok(!/undefined|NaN|null/.test(doc));
    assert.equal(doc.includes("묻는 말을 다시 정하기"), ask !== "first");
  }
  assert.ok(handoff({ policy: START, first, last: first, attempts: 1, ask: "ok", fix: "none" }).includes("정한 규칙이 없어요."));
});
