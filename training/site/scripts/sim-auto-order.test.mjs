// "추천대로 시켰더니" 시뮬레이션(lib/sim/auto-order.ts)의 추천, 발주, 채점, 문서를 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ALWAYS, AS_IS, CHANGES, DAYS_IN_WEEK, EDITS, FIRST, FIRST_DAYS, HIDDEN, HIDDEN_DAYS, LIMITS, OUTSIDE, PRACTICE, RANGE, REVIEW, SIGNAL_KEYS, SOLDOUTS, START,
  advice, applyWidth, grade, groupEdits, handoff, hiddenPeriod, judge, minutes, play, run, settle, total, widthOf,
} = createRequire(import.meta.url)("../lib/sim/auto-order.ts");

const rule = (event, closed, rain, talk, soldout, none, how) => ({ widths: { event, closed, rain, talk, soldout, none }, soldout: how });
const BEST = rule(40, -30, -10, 0, 0, 0, "fill");
const OTHER = rule(40, -40, -10, 0, 10, 0, "asis");
const score = (g) => [g.waste, g.short, g.minutes, g.pass];
const mean = (r, f) => { let s = 0; for (let i = 1; i <= 30; i++) s += grade(hiddenPeriod(i), r)[f]; return s / 30; };

test("통과하는 풀이가 여럿이고, 품절을 다루는 길도 둘이다", () => {
  assert.deepEqual(score(grade(HIDDEN, BEST)), [241, 328, 209, true]);
  assert.deepEqual(score(grade(HIDDEN, OTHER)), [313, 326, 205, true]);
  for (const r of [rule(40, -30, 0, 0, 0, 0, "fill"), rule(40, -20, -10, 0, 0, 0, "fill"), rule(50, -30, -10, 0, 0, 0, "fill")]) assert.ok(grade(HIDDEN, r).pass, JSON.stringify(r));
});

test("처음 설정, 추천 그대로, 모든 날 고치기는 미달이다", () => {
  assert.deepEqual(score(grade(HIDDEN, START)), [635, 364, 205, false]);
  assert.deepEqual(score(grade(HIDDEN, AS_IS)), [263, 811, 0, false]);
  assert.deepEqual(score(grade(HIDDEN, ALWAYS)), [771, 220, 360, false]);
});

test("쉽게 떠오르는 답도 미달이다", () => {
  // 기록에 보인 만큼만 늘리기, 품절 난 날을 빼기, 넉넉히 더하기, 들은 이야기마다 늘리기
  for (const r of [rule(20, -30, -10, 0, 0, 0, "fill"), { ...BEST, soldout: "asis" }, { ...BEST, soldout: "skip" }, rule(40, -30, -10, 0, 0, 10, "fill"), rule(40, -30, -10, 20, 0, 0, "fill")]) {
    assert.equal(grade(HIDDEN, r).pass, false, JSON.stringify(r));
  }
});

test("통과하는 규칙은 고를 수 있는 규칙 가운데 드물다", () => {
  let all = 0, good = 0;
  for (const e of [0, 10, 20, 30, 40, 50]) for (const c of [0, -10, -20, -30, -40, -50]) for (const r of [0, -10, -20]) for (const t of [0, 10, 20]) for (const d of [0, 10, 20]) for (const n of [0, 10]) for (const s of Object.keys(SOLDOUTS)) {
    all++;
    if (grade(HIDDEN, rule(e, c, r, t, d, n, s)).pass) good++;
  }
  assert.ok(good >= 5 && good / all < 0.02, `${good}/${all}`);
});

test("흔들림을 서른 번 바꿔도 규칙의 우열은 그대로다", () => {
  assert.ok(mean(BEST, "short") < mean(AS_IS, "short") * 0.6);
  assert.ok(mean(BEST, "waste") < mean(START, "waste") * 0.6);
  // 품절을 어림해 넣으면 모자란 양이 줄고, 그날을 빼는 것은 그대로 넣는 것과 거의 같아요.
  const [asis, skip, fill] = ["asis", "skip", "fill"].map((how) => mean({ ...BEST, soldout: how }, "short"));
  assert.ok(fill < asis * 0.8 && Math.abs(asis - skip) < asis * 0.05, `${asis} ${skip} ${fill}`);
  for (const bad of [START, AS_IS, ALWAYS]) for (let i = 1; i <= 30; i++) assert.equal(grade(hiddenPeriod(i), bad).pass, false);
});

test("발주는 그날 뒤의 일과 그날 손님이 찾은 양을 쓰지 않는다", () => {
  const cut = 10, other = structuredClone(HIDDEN);
  for (const g of other.goods) g.demand.forEach((d, i) => { if (i >= cut) d.need = 999; });
  const a = run(HIDDEN, BEST), b = run(other, BEST);
  a.forEach((l, i) => { if (l.day <= cut) assert.deepEqual([l.rec, l.order], [b[i].rec, b[i].order]); });
  // 판매 기록만 쓰는 방법은 품절 뒤에 얼마나 더 찾았는지에 영향을 받지 않아요.
  const more = structuredClone(HIDDEN), base = run(HIDDEN, { ...BEST, soldout: "asis" });
  for (const l of base) if (l.short) more.goods.find((g) => g.name === l.good).demand[l.day].need += 50;
  assert.deepEqual(run(more, { ...BEST, soldout: "asis" }).map((l) => l.order), base.map((l) => l.order));
});

test("남은 양, 모자란 양, 품절 시각이 맞다", () => {
  assert.deepEqual(settle(100, 80), { sold: 80, short: 0, waste: 20, soldOutAt: null });
  assert.deepEqual(settle(60, 120), { sold: 60, short: 60, waste: 0, soldOutAt: 14 });
  assert.deepEqual(settle(80, 80), { sold: 80, short: 0, waste: 0, soldOutAt: null });
  for (const l of [...run(HIDDEN, START), ...run(PRACTICE, ALWAYS)]) {
    assert.equal(l.sold + l.waste, l.order);
    assert.equal(l.sold + l.short, l.need);
    assert.ok(l.soldOutAt === null || (l.soldOutAt >= 8 && l.soldOutAt < 20));
  }
});

test("소식이 겹치면 폭을 더하고, 시간은 고친 횟수와 품절 횟수로 센다", () => {
  assert.equal(widthOf(BEST, ["event", "rain"]), 30);
  assert.equal(applyWidth(120, 40), 168);
  const lines = run(HIDDEN, BEST), t = total(lines);
  assert.equal(minutes(lines, BEST), t.edits * 5 + t.dry * 2);
  assert.equal(minutes(run(HIDDEN, AS_IS), AS_IS), 0);
});

test("직접 발주: 하루씩 이어지고, 마지막 날 뒤에는 추천이 없다", () => {
  assert.equal(FIRST_DAYS.length, 12);
  assert.deepEqual(play([]).lines, []);
  let picks = [];
  for (let i = 0; i < 12; i++) {
    const { lines, next } = play(picks);
    assert.equal(lines.length, i);
    assert.ok(next.rec > 0);
    picks = [...picks, CHANGES[i % CHANGES.length]];
    assert.deepEqual(play(picks).lines.slice(0, i), lines);
    assert.equal(play(picks).lines[i].order, applyWidth(next.rec, picks[i]));
  }
  assert.equal(play(picks).next, null);
  assert.deepEqual(total(play(Array(12).fill(0)).lines), total(run(FIRST, AS_IS)));
});

test("직접 발주: 확정된 소식에만 고치면 추천 그대로보다 버린 양과 모자란 양이 모두 적다", () => {
  const wise = FIRST_DAYS.map((d) => (d.news.includes("event") ? 40 : d.news.includes("closed") ? -40 : d.news.includes("rain") ? -20 : 0));
  const a = total(play(wise).lines), b = total(play(Array(12).fill(0)).lines);
  assert.ok(a.waste < b.waste && a.short < b.short, `${JSON.stringify(a)} ${JSON.stringify(b)}`);
});

test("고친 기록: 판매 기록으로 알 수 있는 것만 판단한다", () => {
  const e = (order, sold, dry) => judge({ reason: "event", width: 0, rec: 100, order, sold, dry });
  assert.deepEqual([e(120, 120, true), e(80, 80, true), e(120, 118, false), e(120, 95, false)], ["better", "unknown", "better", "worse"]);
  for (const view of ["reason", "size", "way"]) {
    const groups = groupEdits(view);
    assert.equal(groups.reduce((s, g) => s + g.n, 0), EDITS.length);
    for (const g of groups) assert.equal(g.better + g.worse + g.unknown, g.n);
  }
  const [event, closed, , talk, dry] = groupEdits("reason");
  assert.ok(event.better >= 8 && event.dry >= 7 && event.seen < 20);
  assert.equal(closed.worse, 0);
  assert.ok(talk.worse >= 10 && dry.worse >= 8);
});

test("같은 입력이면 결과가 같고, 다른 seed면 다르다", () => {
  assert.deepEqual(hiddenPeriod(21), HIDDEN);
  assert.deepEqual(grade(HIDDEN, BEST), grade(HIDDEN, BEST));
  assert.notDeepEqual(hiddenPeriod(22), HIDDEN);
});

test("채점 자료의 모양과 날마다 합계가 맞다", () => {
  assert.deepEqual([HIDDEN_DAYS.length, PRACTICE.days.length, HIDDEN.goods.length, DAYS_IN_WEEK], [24, 12, 3, 6]);
  const g = grade(HIDDEN, BEST);
  assert.deepEqual([g.days.length, g.weeks.length], [24, 4]);
  for (const f of ["waste", "short"]) {
    assert.equal(g.days.reduce((s, d) => s + d[f], 0), g[f]);
    assert.equal(g.by.reduce((s, d) => s + d[f], 0), g[f]);
  }
  for (const k of SIGNAL_KEYS) assert.ok(START.widths[k] >= RANGE.min && START.widths[k] <= RANGE.max && START.widths[k] % RANGE.step === 0);
  assert.deepEqual(LIMITS, { waste: 330, short: 330, minutes: 240 });
});

test("미달이면 다시 볼 곳을 알려 주고, 통과면 알려 주지 않아도 된다", () => {
  assert.match(advice(grade(HIDDEN, START), START).join(), /확인 안 된 이야기/);
  assert.match(advice(grade(HIDDEN, AS_IS), AS_IS).join(), /4주차 추천은/);
  for (const e of [0, 20, 40]) for (const c of [0, -30, -50]) for (const t of [0, 20]) for (const how of Object.keys(SOLDOUTS)) {
    const r = rule(e, c, 0, t, 0, 0, how), g = grade(HIDDEN, r), tips = advice(g, r);
    if (!g.pass) assert.ok(tips.length > 0, JSON.stringify(r));
    assert.doesNotMatch(tips.join(), /NaN|undefined/);
  }
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const bad = grade(HIDDEN, START), good = grade(HIDDEN, BEST), mine = Array(12).fill(0);
  const a = handoff({ rule: BEST, first: bad, last: good, attempts: 2, mine, outside: "log", review: "four" });
  assert.match(a, /\| 건물 행사 확정 \| 40% 늘린다 \|/);
  assert.match(a, /첫 채점: 버린 양 635개.*미달/);
  assert.match(a, /마지막 채점: 버린 양 241개.*통과 \(2번째\)/);
  const b = handoff({ rule: START, first: bad, last: bad, attempts: 1, mine, outside: "never", review: "undecided" });
  assert.match(b, /- \[ \] 확인 안 된 이야기/);
  assert.match(b, /- \[ \] 규칙을 다시 볼 날짜 정하기/);
  const docs = Object.keys(OUTSIDE).flatMap((outside) => Object.keys(REVIEW).map((review) => handoff({ rule: BEST, first: good, last: good, attempts: 1, mine, outside, review })));
  assert.equal(new Set([a, b, ...docs]).size, docs.length + 2);
  for (const d of [a, b, ...docs]) assert.doesNotMatch(d, /undefined|NaN/);
});
