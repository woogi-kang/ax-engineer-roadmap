// "고쳐서 늘어난 걸까요?" 시뮬레이션(lib/sim/tool-usage.ts)의 사용 기록, 재는 방법, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  BEST_PAIR, CLAIMS, COMPARE, COUNTS, HIDDEN, NEXT, OPENING, PAIRING, PAIRS, PAIR_FACTS, POST, PRACTICE, PRE, RANGE, REPORTS, RISE, START, WEEKS_LIMIT,
  action, grade, handoff, hiddenSet, measure, mismatch, pairing, practiceSet, scaled,
} = createRequire(import.meta.url)("../lib/sim/tool-usage.ts");

/** 화면의 버튼과 슬라이더로 만들 수 있는 풀이 */
const BEST = { pair: "similar", count: "done", pre: 8, post: 4, min: 25 };
const steps = ([from, to, by]) => Array.from({ length: (to - from) / by + 1 }, (_, i) => from + i * by);
const everyMethod = Object.keys(PAIRS).flatMap((pair) => Object.keys(COUNTS).flatMap((count) => steps(RANGE.pre).flatMap((pre) => steps(RANGE.post).flatMap((post) => steps(RANGE.min).map((min) => ({ pair, count, pre, post, min }))))));
const summary = (g) => [g.ok, g.never, g.wrong, g.pass];
const byId = (g, id) => g.rows.find((r) => r.item.id === id);
const seeds = Array.from({ length: 30 }, (_, i) => i + 1);
const passRate = (m) => seeds.filter((s) => grade(hiddenSet(s), m).pass).length / seeds.length;

test("화면에서 고를 수 있는 방법으로 연습과 채점을 모두 통과한다", () => {
  assert.deepEqual(summary(grade(PRACTICE, BEST)), [6, 0, 0, true]);
  assert.deepEqual(summary(grade(HIDDEN, BEST)), [15, 0, 1, true]);
  assert.ok(everyMethod.some((m) => JSON.stringify(m) === JSON.stringify(BEST)));
  assert.ok(everyMethod.some((m) => JSON.stringify(m) === JSON.stringify(START)));
});

test("회사가 쓰던 방법은 미달이고, 견줄 도구가 없거나 연 횟수만 세면 무엇을 골라도 미달이다", () => {
  assert.deepEqual(summary(grade(HIDDEN, START)), [8, 7, 1, false]);
  for (const m of everyMethod) if (m.pair !== "similar" || m.count === "runs") assert.equal(grade(HIDDEN, m).pass, false, JSON.stringify(m));
});

test("너무 짧게 재면 금지가 나오고, 무조건 길게 재면 기간 한도를 넘는다", () => {
  assert.ok(grade(HIDDEN, { ...BEST, post: 1 }).never > 0);
  assert.ok(grade(HIDDEN, { ...BEST, pre: 1 }).never > 0);
  const long = grade(HIDDEN, { ...BEST, post: 8 });
  assert.deepEqual([long.never, long.checks.map((c) => c.ok)], [0, [true, true, false]]);
  assert.ok(long.weeks > WEEKS_LIMIT);
});

test("최소 차이를 아주 크게 잡아 다 멈추면 효과 있는 개선을 놓쳐서 미달이다", () => {
  const strict = grade(HIDDEN, { ...BEST, min: 60 });
  assert.deepEqual([strict.never, strict.pass], [0, false]);
  assert.ok(grade(HIDDEN, { ...BEST, min: 5 }).never > 0);
});

test("통과하는 방법은 여럿이지만 드물고, 연습만 통과하는 방법도 있다", () => {
  const good = everyMethod.filter((m) => grade(HIDDEN, m).pass);
  assert.ok(good.length >= 20 && good.length / everyMethod.length < 0.03, `${good.length}/${everyMethod.length}`);
  assert.ok(new Set(good.map((m) => `${m.post}/${m.min}`)).size >= 5);
  assert.ok(everyMethod.some((m) => grade(PRACTICE, m).pass && !grade(HIDDEN, m).pass));
});

test("실제 효과를 바꿔도 관측 기록이 같으면 결정이 그대로다", () => {
  for (const m of [START, BEST, ...COMPARE.map((c) => c.m)]) {
    const flipped = HIDDEN.map((c) => ({ ...c, truth: c.truth ? 0 : 50 }));
    const a = grade(HIDDEN, m), b = grade(flipped, m);
    assert.deepEqual(a.rows.map((r) => r.reading), b.rows.map((r) => r.reading));
    assert.equal(a.weeks, b.weeks);
    // 채점은 실제 효과로 하니 판정은 모두 뒤집혀요.
    for (const [i, r] of a.rows.entries()) assert.equal(r.tone === "ok", b.rows[i].tone !== "ok", r.item.id);
  }
  for (const c of [...PRACTICE, ...HIDDEN]) {
    assert.deepEqual(Object.keys(c.log).sort(), ["fixed", "pool"]);
    for (const t of [c.log.fixed, ...c.log.pool]) assert.deepEqual(Object.keys(t).sort(), ["done", "name", "runs"]);
    // 기록만 넘겨도 재는 데 모자란 것이 없어요.
    assert.deepEqual(measure(structuredClone(c.log), BEST), measure(c.log, BEST));
  }
});

test("재는 기간 뒤의 기록은 결정에 쓰지 않는다", () => {
  for (const c of HIDDEN) {
    const r = measure(c.log, BEST), end = PRE + r.last.post, log = structuredClone(c.log);
    for (const t of [log.fixed, ...log.pool]) for (const k of ["runs", "done"]) t[k].fill(9999, end);
    assert.deepEqual(measure(log, BEST), r, c.id);
  }
});

test("흔들림을 서른 번 바꿔도 좋은 방법은 대체로 통과하고 나쁜 방법은 떨어진다", () => {
  for (const min of [25, 30]) assert.ok(passRate({ ...BEST, min }) >= 0.85, `${min}: ${passRate({ ...BEST, min })}`);
  for (const bad of [START, { ...BEST, pair: "none" }, { ...BEST, pair: "any" }, { ...BEST, count: "runs" }, { ...BEST, pre: 1 }, { ...BEST, post: 1 }, { ...BEST, post: 8 }, { ...BEST, min: 5 }, { ...BEST, min: 60 }]) {
    assert.ok(passRate(bad) <= 0.1, `${JSON.stringify(bad)}: ${passRate(bad)}`);
  }
  assert.ok(seeds.filter((s) => grade(practiceSet(s), BEST).pass).length / seeds.length >= 0.8);
});

test("같은 입력이면 결과가 같다", () => {
  assert.deepEqual(hiddenSet(7), HIDDEN);
  assert.deepEqual(practiceSet(7), PRACTICE);
  assert.deepEqual(grade(HIDDEN, BEST), grade(HIDDEN, BEST));
  assert.notDeepEqual(hiddenSet(8)[0].log, HIDDEN[0].log);
});

test("번호와 제목이 겹치지 않고, 기록과 설명이 모두 있다", () => {
  const all = [...PRACTICE, ...HIDDEN];
  for (const key of ["id", "title", "change", "note"]) assert.equal(new Set(all.map((c) => c[key])).size, all.length, key);
  assert.deepEqual([PRACTICE.length, HIDDEN.length, HIDDEN.filter((c) => c.truth > 0).length], [6, 16, 8]);
  for (const c of [...all, PAIRING]) {
    assert.equal(new Set([c.title, ...c.log.pool.map((t) => t.name)]).size, 7, c.id);
    for (const t of [c.log.fixed, ...c.log.pool]) {
      assert.deepEqual([t.runs.length, t.done.length], [PRE + POST, PRE + POST]);
      t.runs.forEach((v, i) => assert.ok(Number.isInteger(v) && Number.isInteger(t.done[i]) && t.done[i] > 0 && t.done[i] <= v, `${c.id} ${t.name} ${i}`));
    }
  }
  for (const m of [START, BEST, { ...BEST, pre: 1, post: 8 }]) for (const r of grade(all, m).rows) assert.doesNotMatch(`${r.why}${action(r.reading)}`, /undefined|NaN|null|Infinity/);
});

test("자료마다 노린 함정이 실제로 작동한다", () => {
  const start = grade(HIDDEN, START), best = grade(HIDDEN, BEST);
  for (const id of ["1", "3", "5", "7", "9", "15"]) assert.deepEqual([byId(start, id).tone, byId(best, id).tone], ["never", "ok"], id);
  // 휴가철에 버틴 도구: 앞뒤만 보면 줄었지만 견주면 효과가 있어요.
  assert.ok(byId(start, "2").reading.last.diff < 0 && byId(best, "2").tone === "ok");
  // 열기만 한 도구와 끝까지 쓰게 된 도구는 세는 것에 따라 결정이 뒤집혀요.
  const opens = grade(HIDDEN, { ...BEST, count: "runs" });
  assert.deepEqual([byId(opens, "3").tone, byId(opens, "10").tone], ["never", "wrong"]);
  // 첫 주만 늘어난 도구와 천천히 퍼진 도구는 1주만 재면 틀려요.
  const quick = grade(HIDDEN, { ...BEST, post: 1 });
  assert.deepEqual([byId(quick, "9").tone, byId(quick, "6").tone], ["never", "wrong"]);
  assert.equal(byId(grade(HIDDEN, { ...BEST, pre: 1 }), "11").tone, "never");
});

test("차이가 기준의 절반과 기준 사이일 때만 같은 기간을 한 번 더 잰다", () => {
  let again = 0;
  for (const m of [BEST, { ...BEST, min: 40 }, { ...BEST, post: 2 }]) for (const { reading: r } of grade(HIDDEN, m).rows) {
    assert.equal(r.again !== null, r.first.diff >= m.min / 2 && r.first.diff < m.min);
    assert.equal(r.last.post, r.again ? m.post * 2 : m.post);
    assert.equal(r.go, r.last.diff >= m.min);
    assert.equal(r.last.diff, r.last.own - r.last.other);
    if (r.again) again++;
  }
  assert.ok(again > 0);
});

test("첫 화면: 고친 도구와 고치지 않은 도구가 비슷하게 늘었다", () => {
  assert.deepEqual([OPENING.fixed.length, OPENING.rest.length], [PRE + 4, PRE + 4]);
  assert.deepEqual(RISE, { fixed: 70, rest: 63 });
  assert.match(CLAIMS.credit, /70%/);
  assert.match(REPORTS.both, /70%.*63%/);
});

test("짝 고르기: 가장 비슷한 도구와 견주면 효과가 거의 없고, 다른 짝은 큰 효과를 낸다", () => {
  const all = PAIRING.log.pool.map((_, i) => pairing(i));
  assert.equal(all.length, PAIR_FACTS.length);
  assert.equal(PAIRING.truth, 0);
  assert.equal(all[BEST_PAIR].gap, Math.min(...all.map((p) => p.gap)));
  assert.ok(Math.abs(all[BEST_PAIR].diff) <= 5);
  for (const [i, p] of all.entries()) if (i !== BEST_PAIR) assert.ok(p.diff >= 40 && p.gap > all[BEST_PAIR].gap * 3, `${i}`);
});

test("고치기 전 평균은 100이고, 같은 도구끼리는 어긋나지 않는다", () => {
  const a = HIDDEN[0].log.fixed.done;
  for (const pre of [1, 4, 8]) {
    const v = scaled(a, pre).slice(PRE - pre, PRE);
    assert.ok(Math.abs(v.reduce((s, x) => s + x, 0) / pre - 100) < 1e-9);
    assert.equal(mismatch(a, a, pre), 0);
  }
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const bad = grade(HIDDEN, START), good = grade(HIDDEN, BEST);
  const a = handoff({ method: BEST, first: bad, last: good, attempts: 2, claim: "credit", pick: 2, report: "both", next: "before" });
  assert.match(a, /첫 채점: 맞음 8\/16, 금지 7건/);
  assert.match(a, /마지막 채점: 맞음 15\/16, 금지 0건.*\(2번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /고친 도구는 70%, 고치지 않은 도구는 63% 늘었다/);
  assert.doesNotMatch(a, /방법 고치기|undefined|NaN|아직 정하지 않음/);
  const b = handoff({ method: START, first: bad, last: bad, attempts: 1, claim: "hold", pick: BEST_PAIR, report: "credit", next: "undecided" });
  assert.match(b, /→ 미달/);
  assert.equal(b.match(/^- 금지 \d+번/gm).length, 7);
  for (const t of [/- \[ \] 효과 없는 개선 7건/, /- \[ \] .*견줄 도구 두기/, /- \[ \] 끝까지 쓴 횟수도 기록하기/, /- \[ \] 보고한 70%에/, /- \[ \] 다음 개선을 어떻게/]) assert.match(b, t);
  const docs = Object.keys(REPORTS).flatMap((report) => Object.keys(NEXT).map((next) => handoff({ method: BEST, first: good, last: good, attempts: 1, claim: "rise", pick: 0, report, next })));
  assert.equal(new Set([a, b, ...docs]).size, docs.length + 2);
});
