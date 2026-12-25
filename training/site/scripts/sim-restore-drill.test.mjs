// "백업은 있다고 했잖아요" 시뮬레이션(lib/sim/restore-drill.ts)의 백업, 되돌리기, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  BUDGET, COMPARE, COPIES, DONE, DOWN_LIMIT, DRILL, EVERY, HIDDEN, KEEP, LOCK, LOSS_LIMIT, NOTICES, OPEN_WITH, PLACE, PRACTICE, START, WHO,
  calendar, clock, cost, costParts, grade, handoff, long, noticeAfter, restore, span, spent, stopped, wasted, wrongLimit,
} = createRequire(import.meta.url)("../lib/sim/restore-drill.ts");

const MONTHLY = { every: "six", keep: "d30", place: "outside", lock: "separate", drill: "month" };
const LONG_KEEP = { every: "six", keep: "d90", place: "outside", lock: "separate", drill: "quarter" };
const k = Object.keys;
const everyPlan = k(EVERY).flatMap((every) => k(KEEP).flatMap((keep) => k(PLACE).flatMap((place) => k(LOCK).flatMap((lock) => k(DRILL).map((drill) => ({ every, keep, place, lock, drill }))))));
const summary = (g) => [g.ok, g.wrong, g.never, g.cost, g.pass];
const by = (p, id, set = HIDDEN) => grade(set, p).rows.find((r) => r.item.id === id);

test("서로 다른 두 갈래의 준비가 연습과 채점을 통과한다", () => {
  assert.deepEqual(summary(grade(HIDDEN, MONTHLY)), [11, 1, 0, 22, true]);
  assert.deepEqual(summary(grade(HIDDEN, LONG_KEEP)), [10, 2, 0, 23, true]);
  for (const p of [MONTHLY, LONG_KEEP]) assert.equal(grade(PRACTICE, p).pass, true);
});

test("처음 준비, 더 자주 백업하기, 연습 없이 멀리 두기, 가장 비싼 것만 고르기는 모두 미달이다", () => {
  assert.deepEqual(COMPARE.map((c) => summary(grade(HIDDEN, c.plan))), [[0, 3, 9, 2, false], [0, 3, 9, 10, false], [0, 11, 1, 19, false], [11, 1, 0, 58, false]]);
  assert.deepEqual(COMPARE[0].plan, START);
  // 가장 비싼 준비는 비용에서만 떨어져요.
  assert.deepEqual(grade(HIDDEN, COMPARE[3].plan).checks.map((c) => c.ok), [true, true, false]);
});

test("통과하는 준비는 드물고, 되돌리기 연습 없이 통과하는 준비는 없다", () => {
  const good = everyPlan.filter((p) => grade(HIDDEN, p).pass);
  assert.ok(good.length >= 2 && good.length / everyPlan.length < 0.03, `${good.length}/${everyPlan.length}`);
  for (const p of good) {
    assert.ok(["quarter", "month", "week"].includes(p.drill));
    assert.notEqual(p.lock, "open");
    assert.notEqual(p.place, "same");
    assert.ok(grade(PRACTICE, p).pass);
  }
  assert.ok(new Set(good.map((p) => p.drill)).size >= 2);
  assert.ok(everyPlan.some((p) => grade(PRACTICE, p).pass && !grade(HIDDEN, p).pass));
});

test("다섯 가지 가운데 하나만 처음대로 되돌려도 미달이다", () => {
  for (const key of k(START)) assert.equal(grade(HIDDEN, { ...MONTHLY, [key]: START[key] }).pass, false, key);
});

test("사고마다 노린 함정이 작동한다", () => {
  const tones = (p, id) => by(p, id).tone;
  assert.equal(tones({ ...MONTHLY, place: "same" }, "1"), "never");
  assert.equal(tones({ ...MONTHLY, place: "other", lock: "open" }, "2"), "never");
  assert.equal(tones({ ...MONTHLY, drill: "none" }, "5"), "never");
  assert.equal(tones({ ...MONTHLY, keep: "d7" }, "7"), "never");
  assert.equal(tones({ ...MONTHLY, place: "other" }, "8"), "wrong");
  assert.equal(tones({ ...MONTHLY, lock: "open" }, "9"), "never");
  assert.equal(tones({ ...MONTHLY, every: "day" }, "10"), "wrong");
  assert.equal(tones(MONTHLY, "11"), "wrong"); // 연습 직후에 생긴 문제는 연습으로도 몰라요.
  for (const id of ["1", "2", "5", "7", "8", "9", "10"]) assert.equal(tones(MONTHLY, id), "ok", id);
});

test("파일 크기만 보면 빈 파일은 알아내고, 빠진 표와 잃은 열쇠는 모른다", () => {
  const size = { ...MONTHLY, drill: "size" };
  assert.notEqual(by(size, "3").out.found, null);
  for (const id of ["4", "5", "11", "12"]) assert.equal(by(size, id).out.found, null, id);
});

test("삭제를 7일 미루는 기능은 디스크 고장에는 소용없다", () => {
  const near = { ...MONTHLY, place: "same", lock: "delay" };
  assert.equal(by(near, "1").out.saved, true);
  assert.equal(by(near, "3").out.wiped, true);
});

test("준비를 늘려서 잃는 자료가 늘어나지는 않는다", () => {
  const worth = (o) => (o.from === null ? Infinity : o.loss);
  for (const i of [...PRACTICE, ...HIDDEN]) for (const p of everyPlan) {
    if (p.keep !== "d90") assert.ok(worth(restore(i, { ...p, keep: "d90" })) <= worth(restore(i, p)));
    if (p.every !== "hour") assert.ok(worth(restore(i, { ...p, every: "hour" })) <= worth(restore(i, p)));
    if (p.drill === "none") assert.ok(worth(restore(i, { ...p, drill: "month" })) <= worth(restore(i, p)));
  }
});

test("모든 준비와 사고에서 숫자와 설명이 온전하고, 같은 입력이면 같은 결과다", () => {
  for (const p of everyPlan) for (const r of grade([...PRACTICE, ...HIDDEN], p).rows) {
    assert.doesNotMatch(r.why, /undefined|NaN|null|Infinity/);
    if (r.out.from !== null) assert.ok(r.out.loss >= 0 && r.out.down > 0);
    assert.equal(r.tone === "ok", r.out.from !== null && r.out.loss <= LOSS_LIMIT && r.out.down <= DOWN_LIMIT);
  }
  assert.deepEqual(grade(HIDDEN, MONTHLY), grade(HIDDEN, MONTHLY));
  for (const p of everyPlan) assert.equal(cost(p), costParts(p).reduce((s, c) => s + c.cost, 0));
  assert.ok(cost(MONTHLY) <= BUDGET && [wrongLimit(4), wrongLimit(12)].join() === "0,2");
});

test("달력은 채점과 같은 백업을 가리킨다", () => {
  for (const p of everyPlan) for (const i of HIDDEN) {
    const days = calendar(i, p), o = restore(i, p), used = days.filter((d) => d.used);
    assert.equal(days.length, 35);
    assert.ok(used.length <= 1 && used.every((d) => d.state === "good"));
    if (o.wiped) assert.ok(days.every((d) => d.state === "gone"));
    // 되돌리지 못한 사고의 달력에 쓸 수 있는 백업이 남아 있으면 안 돼요.
    if (o.from === null) assert.ok(days.every((d) => d.state !== "good"), `${i.id} ${Object.values(p)}`);
  }
});

test("첫 사고: 백업 다섯 개 가운데 두 개만 열리고 온전한 최근 백업은 없다", () => {
  assert.deepEqual(COPIES.filter((c) => c.usable).map((c) => c.id), k(OPEN_WITH));
  const blind = ["A", "B", "C", "D"].map((id) => ({ id, kind: "restore" }));
  const careful = [...COPIES.map((c) => ({ id: c.id, kind: "look" })), { id: "D", kind: "restore" }];
  assert.deepEqual([spent(blind), wasted(blind), stopped(blind, "D")], [105, 65, 165]);
  assert.deepEqual([spent(careful), wasted(careful), stopped(careful, "D")], [55, 0, 115]);
  assert.deepEqual([clock(0), clock(165), span(165), span(60), span(0)], ["14:00", "16:45", "2시간 45분", "1시간", "0분"]);
  for (const n of k(NOTICES)) assert.notEqual(noticeAfter(n, 165), "");
  assert.notEqual(noticeAfter("hour", 60), noticeAfter("hour", 61));
  assert.deepEqual([long(0), long(5), long(47), long(48), long(126)], ["1시간 미만", "5시간", "47시간", "2일", "5일 6시간"]);
});

test("번호와 제목이 겹치지 않는다", () => {
  const all = [...PRACTICE, ...HIDDEN];
  assert.deepEqual([PRACTICE.length, HIDDEN.length], [4, 12]);
  for (const key of ["id", "title"]) assert.equal(new Set(all.map((i) => i[key])).size, all.length);
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const bad = grade(HIDDEN, START), good = grade(HIDDEN, MONTHLY);
  const log = [{ id: "B", kind: "restore" }, { id: "D", kind: "look" }, { id: "D", kind: "restore" }];
  const base = { log, opened: "D", notice: "hour" };
  const a = handoff({ ...base, plan: MONTHLY, first: bad, last: good, attempts: 2, who: "turn", done: "counts" });
  assert.match(a, /첫 채점: 시간 안에 되돌림 0\/12, 되돌리지 못함 9건/);
  assert.match(a, /마지막 채점: 시간 안에 되돌림 11\/12.*\(2번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /\| 외부 저장소 사본 \(오늘 03:30\) \| 25분 \| 빈 파일 \|/);
  assert.doesNotMatch(a, /준비 고치기|undefined|NaN|아직 정하지 않음/);
  const b = handoff({ ...base, plan: START, first: bad, last: bad, attempts: 1, who: "undecided", done: "opens" });
  assert.match(b, /→ 미달/);
  for (const t of [/- \[ \] 되돌리지 못한 사고 9건/, /- \[ \] 되돌리기 연습 날짜/, /- \[ \] 운영 열쇠로 백업을/, /- \[ \] 되돌리기 연습을 맡을/, /- \[ \] 열린 자료의 건수/]) assert.match(b, t);
  const docs = k(WHO).flatMap((who) => k(DONE).map((done) => handoff({ ...base, plan: MONTHLY, first: good, last: good, attempts: 1, who, done })));
  assert.equal(new Set([a, b, ...docs]).size, docs.length + 2);
});
