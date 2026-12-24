// "닷새 동안 소식이 없었어요" 시뮬레이션(lib/sim/silent-job.ts)의 실행 기록, 알림, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ALL_ON, DAILY_LIMIT, DAY, FAIL_ONLY, FALSE_LIMIT, FIX, HIDDEN, JOBS, OPENING, PRACTICE, WAITS,
  dayNotes, handoff, nightCost, simulate, slots, span, stamp,
} = createRequire(import.meta.url)("../lib/sim/silent-job.ts");

const on = (wait, zero = true, done = false) => ({ fail: true, done, silent: true, zero, wait });
/** 화면의 체크 상자와 기다릴 시간만으로 만들 수 있는 풀이 */
const BEST = { hourly: on(60, false), nightly: on(120), weekday: on(60) };
const patch = (job, change) => ({ ...BEST, [job]: { ...BEST[job], ...change } });
const each = (change) => Object.fromEntries(Object.entries(BEST).map(([k, v]) => [k, { ...v, ...change }]));
const summary = (r) => [r.onTime, r.never, r.falses, r.pass];
const periods = { OPENING, PRACTICE, HIDDEN };

test("첫 화면: 실패 알림만 켜면 알림은 0개인데 정산 파일이 다섯 번 비어 있다", () => {
  const r = simulate(OPENING, FAIL_ONLY);
  assert.equal(r.alerts.length, 0);
  assert.deepEqual(r.runs.filter((x) => x.state !== "ok" && x.job !== "hourly").map((x) => [x.job, x.state, stamp(x.due).slice(3)]),
    ["목", "금", "토", "일", "월"].map((d) => ["nightly", "absent", `${d} 02:00`]));
});

test("예약 작업 세 개는 주기가 다르고, 사고는 예정 시각에 시작해 서로 겹치지 않는다", () => {
  assert.deepEqual(JOBS.map((j) => Array.from({ length: 7 }, (_, d) => slots(j.id, d).length)), [Array(7).fill(24), Array(7).fill(1), [1, 1, 1, 1, 1, 0, 0]]);
  for (const [name, p] of Object.entries(periods)) {
    for (const i of p.incidents) {
      assert.ok(slots(i.job, Math.floor(i.from / DAY)).includes(i.from), `${name} ${i.id}`);
      assert.ok(i.until - i.from > DAY && i.until <= p.end, `${name} ${i.id}`);
      for (const o of p.incidents) if (o !== i && o.job === i.job) assert.ok(o.until <= i.from || i.until <= o.from, `${name} ${i.id} ${o.id}`);
    }
    for (const [job, due] of p.slow) {
      assert.ok(slots(job, Math.floor(due / DAY)).includes(due), `${name} ${stamp(due)}`);
      assert.ok(!p.incidents.some((i) => i.job === job && due >= i.from && due < i.from + DAY), `${name} ${stamp(due)}`);
    }
  }
});

test("사고 번호와 제목이 겹치지 않고, 숨긴 사고에 네 종류가 모두 있다", () => {
  const all = [...OPENING.incidents, ...PRACTICE.incidents, ...HIDDEN.incidents];
  for (const key of ["id", "title", "note"]) assert.equal(new Set(all.map((i) => i[key])).size, all.length, key);
  assert.equal(HIDDEN.incidents.length, 9);
  assert.deepEqual([...new Set(HIDDEN.incidents.map((i) => i.kind))].sort(), ["absent", "empty", "fail", "hang"]);
});

test("작업마다 다르게 정한 풀이는 연습과 채점을 모두 통과한다", () => {
  assert.deepEqual(summary(simulate(PRACTICE, BEST)), [4, 0, 1, true]);
  assert.deepEqual(summary(simulate(HIDDEN, BEST)), [9, 0, 1, true]);
  for (const s of Object.values(BEST)) assert.ok(WAITS.includes(s.wait));
});

test("실패 알림만 켠 설정은 미달이고, 놓친 것은 모두 실패가 아닌 사고다", () => {
  const r = simulate(HIDDEN, FAIL_ONLY);
  assert.deepEqual(summary(r), [3, 6, 0, false]);
  for (const row of r.rows) assert.equal(row.tone === "never", row.incident.kind !== "fail", row.incident.id);
});

test("알림을 모두 켜면 사고는 다 알아도 하루 평균 한도를 넘어 미달이다", () => {
  const all = simulate(HIDDEN, ALL_ON);
  assert.equal(all.onTime, 9);
  assert.ok(all.perDay > DAILY_LIMIT);
  assert.equal(all.pass, false);
  // 나머지가 모두 좋아도 성공 알림 때문에 한도를 넘어요.
  assert.deepEqual(simulate(HIDDEN, each({ done: true })).checks.map((c) => c.ok), [true, false, true]);
});

test("기다릴 시간이 너무 짧으면 정상인데도 울려서 미달이다", () => {
  for (const [job, wait] of [["hourly", 10], ["nightly", 60], ["weekday", 30]]) {
    const r = simulate(HIDDEN, patch(job, { wait }));
    assert.equal(r.onTime, 9, job);
    assert.ok(r.falses > FALSE_LIMIT, job);
    assert.equal(r.pass, false, job);
  }
});

test("기다릴 시간이 너무 길면 늦게 알아서 미달이고, 하루를 기다리면 금지다", () => {
  for (const [job, wait] of [["hourly", 120], ["nightly", 480], ["weekday", 240]]) {
    const r = simulate(HIDDEN, patch(job, { wait }));
    assert.deepEqual([r.never, r.pass], [0, false], job);
    assert.ok(r.rows.some((x) => x.tone === "wrong" && x.incident.job === job), job);
    assert.ok(simulate(HIDDEN, patch(job, { wait: 1440 })).never > 0, job);
  }
});

test("세 작업에 똑같은 설정을 쓰면 무엇을 골라도 통과하지 못한다", () => {
  for (let bits = 0; bits < 16; bits++) {
    for (const wait of WAITS) {
      const s = { fail: !!(bits & 1), done: !!(bits & 2), silent: !!(bits & 4), zero: !!(bits & 8), wait };
      assert.equal(simulate(HIDDEN, { hourly: s, nightly: s, weekday: s }).pass, false, JSON.stringify(s));
    }
  }
});

test("풀이에서 알림을 하나라도 끄면 하루가 지나도록 모르는 사고가 생긴다", () => {
  for (const { id } of JOBS) {
    for (const rule of ["fail", "silent", "zero"]) {
      if (!BEST[id][rule]) continue;
      assert.ok(simulate(HIDDEN, patch(id, { [rule]: false })).never > 0, `${id} ${rule}`);
    }
  }
  // 새벽마다 0건이 정상인 작업에는 0건 알림이 짐이 돼요.
  assert.ok(simulate(HIDDEN, patch("hourly", { zero: true })).falses > FALSE_LIMIT);
});

test("같은 까닭의 알림은 이어지는 동안 하나만 보내고, 켠 규칙으로만 보낸다", () => {
  const r = simulate(HIDDEN, BEST);
  for (const i of HIDDEN.incidents) assert.equal(r.alerts.filter((a) => a.incident === i.id).length, 1, i.id);
  for (const p of Object.values(periods)) {
    for (const set of [FAIL_ONLY, BEST, ALL_ON]) for (const a of simulate(p, set).alerts) assert.ok(set[a.job][a.rule] && a.at < p.end);
    assert.equal(simulate(p, each({ fail: false, silent: false, zero: false })).alerts.length, 0);
  }
});

test("알림을 받으면 정한 시간 뒤에 고쳐져서 빨리 알수록 망가진 실행이 적다", () => {
  const lost = [BEST, patch("hourly", { wait: 240 }), patch("hourly", { silent: false })].map((s) => simulate(HIDDEN, s).lost);
  assert.ok(lost[0] < lost[1] && lost[1] < lost[2], lost.join());
  const r = simulate(HIDDEN, BEST);
  for (const { incident, alert } of r.rows) {
    for (const x of r.runs) if (x.job === incident.job && x.due >= alert.at + FIX && x.due < incident.until) assert.equal(x.incident, null, incident.id);
  }
});

test("같은 입력이면 결과가 같고 시각은 모두 정수다", () => {
  for (const p of Object.values(periods)) {
    const r = simulate(p, ALL_ON);
    assert.deepEqual(r, simulate(p, ALL_ON));
    for (const x of r.runs) assert.ok(Number.isInteger(x.due) && (x.end === null || (Number.isInteger(x.end) && x.end > x.due)));
    assert.ok(r.alerts.every((a, i) => i === 0 || r.alerts[i - 1].at <= a.at));
  }
});

test("모든 칸과 사고에 읽을 설명이 있다", () => {
  for (const p of [PRACTICE, HIDDEN]) for (const set of [FAIL_ONLY, BEST, ALL_ON]) {
    const r = simulate(p, set);
    for (const { id } of JOBS) for (let d = 0; d < 14; d++) assert.doesNotMatch(dayNotes(r, id, d).join(" ") || "undefined", /undefined|NaN|null/);
    for (const row of r.rows) assert.doesNotMatch(row.why, /undefined|NaN|null/);
    for (const a of r.alerts) if (a.rule !== "done") assert.ok((a.incident === null) !== (a.excuse === null), stamp(a.at));
  }
  assert.deepEqual([span(4), span(60), span(135), span(3 * DAY + 480)], ["4분", "1시간", "2시간 15분", "3일 8시간"]);
});

test("밤 알림을 아침에 모으면 매시간 도는 작업의 사고가 늦어진다", () => {
  const r = simulate(HIDDEN, BEST);
  assert.deepEqual(["all", "pay", "morning"].map((p) => nightCost(r, p)), [{ wakes: 5, late: 0 }, { wakes: 2, late: 0 }, { wakes: 0, late: 2 }]);
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const good = simulate(HIDDEN, BEST), bad = simulate(HIDDEN, FAIL_ONLY);
  const a = handoff({ set: BEST, first: bad, last: good, attempts: 2, guess: { hourly: "fine", nightly: "fine", weekday: "unknown" }, who: "duty", night: "pay" });
  assert.match(a, /첫 채점: 제때 안 사고 3\/9, 하루가 지나도록 모른 사고 6개/);
  assert.match(a, /마지막 채점: 제때 안 사고 9\/9.*\(2번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /정산 파일 만들기.*예정 시각부터 2시간 동안 소식이 없으면/);
  assert.match(a, /2번 깨고/);
  assert.doesNotMatch(a, /놓치거나 늦은 사고|알림 고치기|정하지 않음|undefined/);
  const b = handoff({ set: FAIL_ONLY, first: bad, last: bad, attempts: 1, guess: { hourly: "unknown", nightly: "unknown", weekday: "unknown" }, who: "undecided", night: "undecided" });
  assert.match(b, /→ 미달/);
  assert.equal(b.match(/놓치거나 늦은 사고/g).length, 6);
  assert.equal(b.match(/- \[ \] .*알도록 알림 고치기/g).length, 6);
  assert.match(b, /- \[ \] 알림을 받을 사람 정하기/);
  const c = handoff({ set: ALL_ON, first: bad, last: simulate(HIDDEN, ALL_ON), attempts: 2, guess: { hourly: "fine", nightly: "fine", weekday: "fine" }, who: "channel", night: "morning" });
  assert.match(c, /- \[ \] 알림을 하루 평균 2개 이하로 줄이기/);
  assert.match(c, /- \[ \] 정상인데 울리는 알림의 규칙과/);
  assert.equal(new Set([a, b, c]).size, 3);
});
