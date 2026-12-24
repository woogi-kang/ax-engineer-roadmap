// "10월에 예산이 떨어졌어요" 시뮬레이션(lib/sim/budget-year.ts)의 하루 계산, 판정, 문서를 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ACT, BLOCK_LIMIT, BOOSTS, CAPS, DAYS, DECEMBER, EXAMS, GROUPS, HIDDEN, LEFT_LIMIT, LESS, MORE, NOW, RECORD, TASKS, TODAY, WHEN, WRONG_LIMIT,
  count, dateText, dayAt, grade, handoff, idle, judge, october, simulate, won,
} = createRequire(import.meta.url)("../lib/sim/budget-year.ts");

const LEAN = { short: "small", draft: "small", record: "big" };
/** 화면의 설정만으로 만들 수 있는 풀이 두 가지. 하나는 처음부터 아끼고, 하나는 절반을 쓴 뒤에 아껴요. */
const BEST = { budget: 500_000_000, cap: 30000, carry: true, boost: 2, models: LEAN, when: "m0", act: "half" };
const LATER = { ...NOW, budget: 800_000_000, cap: 50000, carry: true, boost: 2, when: "p50", act: "save" };
const summary = (g) => [g.ok, g.wrong, g.never, g.pass];
const years = [RECORD, MORE, LESS, ...HIDDEN];
const rules = [NOW, BEST, LATER, { ...NOW, cap: 5000 }, { ...BEST, when: "p80", act: "stop" }, { ...NOW, budget: 1_000_000_000, act: "save", when: "m20" }];

test("첫 화면: 올해 규칙으로 올해 기록을 돌리면 10월 17일에 돈이 떨어진다", () => {
  const x = simulate(RECORD, NOW);
  assert.equal(x.end.day, TODAY);
  assert.equal(dateText(TODAY), "10월 17일");
  assert.equal(x.left[TODAY], 0);
  assert.ok(x.left[TODAY - 1] > 0);
  assert.equal(dateText(x.warned[0][0]), "9월 27일");
  assert.equal(judge(NOW, x).tone, "never");
  assert.ok(EXAMS.some((e) => TODAY >= e.from && TODAY <= e.to));
});

test("하루씩 뺀 돈을 모두 더하면 예산과 1원도 어긋나지 않는다", () => {
  for (const y of years) for (const r of rules) {
    const x = simulate(y, r), name = `${y.title} ${r.budget} ${r.cap}`;
    assert.equal(x.left.length, DAYS);
    assert.equal(x.spent + x.left[DAYS - 1], r.budget, name);
    assert.equal(x.months.reduce((n, m) => n + m.spent, 0), x.spent, name);
    assert.equal(GROUPS.flatMap((g) => TASKS.map((t) => x.cells[g.id][t.id])).reduce((a, b) => a + b, 0), x.spent, name);
    x.left.forEach((l, d) => assert.ok(Number.isInteger(l) && l >= 0 && l <= (d ? x.left[d - 1] : r.budget), `${name} ${dateText(d)}`));
    assert.equal(x.months[11].left, x.left[DAYS - 1]);
  }
});

test("막힌 요청은 까닭별로 나눠도 합이 같고, 보낸 요청보다 많지 않다", () => {
  for (const y of years) for (const r of rules) {
    const x = simulate(y, r), sum = Object.values(x.causes).reduce((a, b) => a + b, 0);
    assert.ok(Math.abs(sum - x.blocked) < 1e-3 && x.blocked <= x.asked + 1e-6, y.title);
    for (const m of x.months) assert.ok(m.blocked >= -1e-6 && m.blocked <= m.asked + 1e-6 && Number.isInteger(Math.round(m.capped * 1e6) / 1e6));
  }
});

test("돈이 넉넉하면 한도를 올릴수록, 시험 기간에 늘릴수록, 남은 한도를 넘길수록 막힌 요청이 늘지 않는다", () => {
  const rich = { ...NOW, budget: 100_000_000_000 };
  const all = (y, r) => simulate(y, r).months.reduce((n, m) => n + m.blocked, 0);
  const caps = CAPS.filter(Boolean);
  for (const y of years) {
    const byCap = [...caps, 0].map((cap) => all(y, { ...rich, cap }));
    byCap.forEach((n, i) => assert.ok(i === 0 || n <= byCap[i - 1] + 1e-6, `${y.title} 한도`));
    assert.equal(Math.round(byCap.at(-1)), 0);
    for (const cap of caps) {
      const byBoost = BOOSTS.map((boost) => all(y, { ...rich, cap, boost }));
      byBoost.forEach((n, i) => assert.ok(i === 0 || n <= byBoost[i - 1] + 1e-6, `${y.title} 시험 기간`));
      assert.ok(all(y, { ...rich, cap, carry: true }) <= byBoost[0] + 1e-6, `${y.title} 넘기기`);
    }
  }
});

test("예산을 늘리면 돈이 떨어지는 날이 당겨지지 않는다", () => {
  for (const y of years) {
    const ends = [3, 5, 8, 12, 15].map((n) => simulate(y, { ...NOW, budget: n * 100_000_000 }).end?.day ?? DAYS);
    ends.forEach((d, i) => assert.ok(i === 0 || d >= ends[i - 1], y.title));
  }
});

test("화면의 설정만으로 통과하는 풀이가 서로 다른 방향으로 두 가지 있다", () => {
  for (const [r, score] of [[BEST, [10, 2, 0, true]], [LATER, [11, 1, 0, true]]]) {
    assert.ok(CAPS.includes(r.cap) && BOOSTS.includes(r.boost) && r.when in WHEN && r.act in ACT && r.budget % 50_000_000 === 0);
    assert.deepEqual(summary(grade(r)), score);
    assert.equal(judge(r, simulate(RECORD, r)).tone, "ok");
  }
});

test("가장 먼저 떠오르는 답은 떨어진다: 올해 그대로, 예산만 늘리기", () => {
  assert.deepEqual(summary(grade(NOW)), [1, 1, 10, false]);
  // 올해 기록으로는 멀쩡해 보여요.
  const more = { ...NOW, budget: 1_000_000_000 };
  assert.equal(judge(more, simulate(RECORD, more)).tone, "ok");
  assert.deepEqual(summary(grade(more)), [5, 4, 3, false]);
  for (let n = 6; n <= 30; n++) assert.equal(grade({ ...NOW, budget: n * 50_000_000 }).pass, false, `${n / 2}억 원`);
});

test("너무 조이는 답도 떨어진다: 모두 같은 낮은 한도, 경고 때 모두 멈추기, 모두 작은 모델", () => {
  for (const cap of [3000, 5000]) for (const base of [NOW, BEST]) {
    const g = grade({ ...base, cap });
    assert.deepEqual([g.never, g.pass], [0, false]);
    assert.ok(g.wrong >= 11, `${cap}`);
  }
  for (const when of ["p50", "p80", "p90", "m0"]) assert.equal(grade({ ...BEST, when, act: "stop" }).pass, false, when);
  assert.equal(grade({ ...BEST, models: { ...LEAN, record: "small" } }).wrong, 12);
  const tight = { budget: 300_000_000, cap: 3000, carry: false, boost: 1, models: { short: "small", draft: "small", record: "small" }, when: "p50", act: "stop" };
  assert.deepEqual(summary(grade(tight)), [0, 12, 0, false]);
});

test("같은 풀이에서 예산을 5,000만 원만 옮겨도 모자라거나 남아서 떨어진다", () => {
  const less = grade({ ...BEST, budget: 450_000_000 }), more = grade({ ...BEST, budget: 550_000_000 });
  assert.ok(!less.pass && less.rows.filter((x) => !x.checks[1].ok).length > WRONG_LIMIT);
  assert.ok(!more.pass && more.rows.filter((x) => !x.checks[2].ok).length > WRONG_LIMIT);
  // 시험 기간에 늘리지 않으면 계정 하나를 나눠 쓴 사람들이 걸리고, 한도를 없애면 계정 몇 개가 모두의 돈을 써요.
  assert.ok(!grade({ ...BEST, boost: 1 }).pass);
  assert.deepEqual(grade({ ...BEST, cap: 0 }).rows.filter((x) => x.tone === "never").map((x) => x.year.id), ["3"]);
});

test("열두 해는 서로 다른 까닭으로 어렵다: 규칙 여러 개에 넣은 결과가 해마다 다르다", () => {
  const probes = [
    NOW, BEST, LATER, { ...LATER, budget: 650_000_000 }, { ...BEST, cap: 0 }, { ...BEST, budget: 400_000_000 }, { ...BEST, budget: 600_000_000 }, { ...BEST, cap: 10000 },
    { ...BEST, cap: 20000, carry: false, boost: 1 }, { ...NOW, budget: 1_000_000_000 }, { ...NOW, budget: 1_500_000_000 },
  ].map(grade);
  const marks = HIDDEN.map((_, i) => probes.map((g) => g.rows[i].checks.map((c) => (c.ok ? "." : "x")).join("")).join(" "));
  assert.equal(new Set(marks).size, HIDDEN.length, marks.join("\n"));
  for (const [i, y] of HIDDEN.entries()) assert.ok(probes.some((g) => g.rows[i].tone !== "ok"), y.title);
});

test("번호와 제목과 배울 점이 겹치지 않고, 모든 해에 판정과 까닭이 있다", () => {
  assert.equal(HIDDEN.length, 12);
  for (const key of ["id", "title", "note"]) assert.equal(new Set(HIDDEN.map((y) => y[key])).size, 12, key);
  for (const r of rules) for (const x of grade(r).rows) {
    assert.ok(["ok", "wrong", "never"].includes(x.tone));
    assert.equal(x.tone === "ok", x.checks.every((c) => c.ok), x.year.title);
    assert.equal(x.tone === "never", x.result.end !== null && x.result.end.day < DECEMBER, x.year.title);
    assert.doesNotMatch(x.why + x.checks.map((c) => c.text).join(), /undefined|NaN|null|Infinity/);
    assert.match(x.why, /요\.$/);
  }
  assert.ok(BLOCK_LIMIT < LEFT_LIMIT);
});

test("같은 규칙이면 결과가 같다", () => {
  for (const r of rules) assert.deepEqual(grade(r), grade(structuredClone(r)));
});

test("달라지는 것이 없는 경고는 알려 준다", () => {
  assert.match(idle({ ...NOW, act: "half" }), /월 한도가 없어서/);
  assert.match(idle({ ...BEST, act: "save" }), /이미 작은 모델/);
  assert.deepEqual([idle(NOW), idle(BEST), idle(LATER)], [null, null, null]);
  for (const r of [{ ...NOW, act: "half", when: "p50" }, { ...BEST, act: "save", budget: 400_000_000 }]) {
    assert.deepEqual(simulate(RECORD, r).left, simulate(RECORD, { ...r, act: "tell" }).left);
  }
});

test("10월 17일에 무엇을 골라도 시험 기간의 일이 막히고, 막히는 양은 서로 다르다", () => {
  const [stop, ask, part] = ["stop", "ask", "part"].map(october);
  assert.equal(stop.blocked, stop.asked);
  assert.ok(ask.blocked > 0 && ask.blocked < part.blocked && part.blocked < stop.blocked);
  assert.ok(ask.need > 200_000_000 && ask.need < 210_000_000);
  assert.ok(part.until > dayAt(11, 22) && part.until < DAYS - 1);
});

test("돈과 건수를 읽기 쉬운 단위로 적는다", () => {
  assert.deepEqual([0, 490, 3000, 10000, 15000, 100000, 50_000_000, 123_456_789, 600_000_000].map(won),
    ["0원", "490원", "3,000원", "1만 원", "1만 5,000원", "10만 원", "5,000만 원", "1억 2,346만 원", "6억 원"]);
  assert.deepEqual([12, 9000, 485_000].map(count), ["12건", "9,000건", "48.5만 건"]);
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const first = { rules: NOW, grade: grade(NOW) };
  const a = handoff({ rules: BEST, first, last: grade(BEST), attempts: 3, october: "ask", who: "pair", spare: "give" });
  assert.match(a, /내년 AI 사용료: 5억 원 \(올해 6억 원\)/);
  assert.match(a, /첫 채점: 맞음 1, 틀림 1, 금지 10/);
  assert.match(a, /마지막 채점: 맞음 10, 틀림 2, 금지 0 \(요구액 5억 원, 3번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /시험·생활기록부 기간의 한도: 평소의 2배/);
  assert.match(a, /- \[ \] ‘기대보다 안 쓴 해’: 돈이 많이 남을 때 할 일 정하기/);
  assert.doesNotMatch(a, /undefined|아직 정하지 않음|규칙 고치기/);
  const b = handoff({ rules: NOW, first, last: first.grade, attempts: 1, october: "stop", who: "undecided", spare: "undecided" });
  assert.match(b, /→ 미달/);
  assert.equal(b.match(/- \[ \] .*규칙 고치기/g).length, 10);
  for (const line of ["한 계정이 한 달에 쓸 수 있는 한도 정하기", "경고를 받은 뒤에 할 일 정하기", "매달 남은 돈을 볼 사람 정하기", "돈이 많이 남을 때 할 일 정하기"]) assert.ok(b.includes(`- [ ] ${line}`), line);
  const c = handoff({ rules: LATER, first, last: grade(LATER), attempts: 2, october: "part", who: "one", spare: "rush" });
  assert.match(c, /12월에 몰아 쓸 지출이 정말 필요한지/);
  assert.equal(new Set([a, b, c]).size, 3);
});
