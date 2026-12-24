// "쉬운 전화만 넘겼더니" 시뮬레이션(lib/sim/call-queue.ts)의 줄 서기 계산, 재생 기록, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ASSUME, ASSUMED, BEFORE, CREW, HANDOFFS, HIDDEN, KINDS, LIMIT, MORNING, PLAN, PRACTICE, RESTS,
  blocked, boardAt, callsOf, checksOf, clock, grade, handoff, hourly, judge, queueLine, reportLine, simulate, span, versus,
} = createRequire(import.meta.url)("../lib/sim/call-queue.ts");

const EASY = ["hours", "paper", "pay"], ALL = KINDS.map((k) => k.id);
/** 화면의 체크 상자, 손잡이, 고르기 칸만으로 만들 수 있는 풀이 */
const BEST = { ai: EASY, crew: 18, rest: 3, handoff: "context", exit: "yes" };
const NAIVE = { ...PLAN, ai: EASY };
const days = [MORNING, PRACTICE, ...HIDDEN];
const policies = { BEFORE, NAIVE, BEST, everything: { ...PLAN, ai: ALL, crew: CREW.min }, slow: { ...BEST, rest: 5, handoff: "restart" } };
const runs = days.flatMap((d) => Object.entries(policies).map(([name, p]) => [`${d.id} ${name}`, simulate(d, p)]));

test("걸려 온 전화는 모두 AI가 끝냈거나 상담사가 끝냈거나 끊은 것 가운데 하나다", () => {
  for (const [name, r] of runs) {
    const { calls, human, ai, lost } = r.stats;
    assert.equal(calls, human + ai + lost, name);
    assert.equal(calls, callsOf(r.day).length, name);
    assert.equal(new Set(r.traces.map((x) => x.call.id)).size, calls, name);
    for (const x of r.traces) {
      assert.equal(x.outcome === "human", x.agent !== null && x.start !== null, name);
      assert.ok(x.end > x.call.at && (x.joined === null || x.joined >= x.call.at) && (x.start === null || x.start >= x.joined), name);
      if (x.outcome === "ai") assert.ok(r.policy.ai.includes(x.call.kind) && x.path === "ai", name);
    }
  }
});

test("상담사는 한 번에 한 통만 받고, 정리와 점심 시간에는 받지 않는다", () => {
  for (const [name, r] of runs) {
    assert.equal(r.agents, r.policy.crew - (r.day.absent ?? 0), name);
    for (let a = 0; a < r.agents; a++) {
      const mine = r.spans.filter((s) => s.agent === a).sort((x, y) => x.from - y.from);
      mine.forEach((s, i) => { assert.ok(s.to > s.from, name); if (i) assert.ok(s.from >= mine[i - 1].to, `${name} ${a}번 ${clock(s.from)}`); });
      assert.equal(mine.filter((s) => s.doing === "lunch").length, r.day === MORNING ? 0 : 1, name);
    }
    assert.equal(r.spans.filter((s) => ["easy", "hard", "over"].includes(s.doing)).length, r.stats.human, name);
  }
});

test("빈 상담사가 있으면 아무도 기다리지 않고, 먼저 선 전화를 먼저 받는다", () => {
  for (const [name, r] of runs) {
    for (let t = 0; t <= r.day.close; t += 300) {
      const b = boardAt(r, t);
      if (b.waiting.length) assert.ok(b.seats.every((s) => s.doing !== "idle"), `${name} ${clock(t)}`);
    }
    const answered = r.traces.filter((x) => x.start !== null).sort((a, b) => a.start - b.start || a.joined - b.joined);
    for (let i = 1; i < answered.length; i++) assert.ok(answered[i].joined >= answered[i - 1].joined || answered[i].start === answered[i - 1].start, name);
  }
});

test("끊은 전화는 정해진 만큼만 기다렸고, 받은 전화는 그 전에 받았다", () => {
  for (const [name, r] of runs) for (const x of r.traces) {
    if (x.joined === null) continue;
    const limit = Math.round(x.call.patience * (x.path === "failed" ? ASSUME.left : 1));
    if (x.outcome === "lost") assert.equal(x.end - x.joined, limit, name);
    else assert.ok(x.start - x.joined <= limit, name);
  }
});

test("같은 입력이면 결과가 같고, 규칙을 바꿔도 걸려 오는 전화는 같다", () => {
  for (const d of days) {
    assert.deepEqual(simulate(d, NAIVE), simulate(d, NAIVE), d.id);
    assert.deepEqual(simulate(d, NAIVE).traces.map((x) => x.call), simulate(d, BEST).traces.map((x) => x.call), d.id);
    for (const c of callsOf(d)) assert.ok([c.at, c.talk, c.patience, c.aiTalk].every(Number.isInteger) && c.at < d.close, d.id);
  }
  assert.equal(new Set(days.map((d) => d.seed)).size, days.length);
});

test("재생할 장면은 기록과 맞고, 어느 때든 전화 수가 보존된다", () => {
  for (const [name, r] of runs) {
    const line = queueLine(r, 600);
    for (let t = 0; t <= r.day.close; t += 600) {
      const b = boardAt(r, t), came = r.traces.filter((x) => x.call.at <= t).length;
      const talking = b.seats.filter((s) => ["easy", "hard", "over"].includes(s.doing)).length;
      assert.equal(b.ai + b.waiting.length + talking + b.human + b.aiDone + b.lost, came, `${name} ${clock(t)}`);
      assert.equal(line[t / 600], b.waiting.length, `${name} ${clock(t)}`);
    }
    assert.equal(hourly(r).reduce((n, h) => n + h.calls, 0), r.stats.calls, name);
  }
});

test("첫 아침: 무엇을 넘겨도 받은 전화는 줄고 한 통은 길어진다", () => {
  const before = simulate(MORNING, BEFORE).stats;
  for (let bits = 1; bits < 32; bits++) {
    const after = simulate(MORNING, { ...PLAN, ai: ALL.filter((_, i) => bits & (1 << i)) }).stats;
    assert.ok(after.human < before.human && after.talk > before.talk, `${bits}`);
  }
  const naive = simulate(MORNING, NAIVE).stats;
  assert.ok(naive.longest > before.longest && naive.blocked > 0);
  assert.deepEqual(versus(before, naive).office[0], { name: "상담사가 받은 전화", before: `${before.human}통`, after: `${naive.human}통` });
});

test("어려운 통화가 이어지면 다음 통화가 길어지고, 숨을 돌리면 처음으로 돌아간다", () => {
  const r = simulate(PRACTICE, { ...BEFORE, crew: 14 });
  for (const x of r.traces) {
    if (x.outcome !== "human" || !x.hard) continue;
    const grow = 1 + ASSUME.grow * Math.min(x.chain - 1, ASSUME.growMax);
    assert.equal(x.end - x.start, Math.round(x.call.talk * grow));
  }
  assert.ok(r.stats.longest > 1);
  assert.equal(simulate(PRACTICE, { ...BEFORE, crew: 14, rest: 3 }).stats.longest, 1);
});

test("화면에서 만들 수 있는 설정으로 통과하고, 쉬운 전화를 남기는 풀이도 있다", () => {
  assert.ok(RESTS.includes(BEST.rest) && BEST.handoff in HANDOFFS && BEST.crew >= CREW.min && BEST.crew <= CREW.max);
  const g = grade(BEST);
  assert.deepEqual([g.pass, g.never, g.wrong], [true, 0, 1]);
  assert.ok(checksOf(simulate(PRACTICE, BEST).stats).every((c) => c.ok));
  assert.equal(grade({ ...BEST, ai: ["hours", "paper"] }).pass, true);
  assert.equal(grade({ ...BEST, ai: ["paper", "pay"], rest: 1 }).pass, true);
});

test("가장 먼저 떠오르는 설정은 미달이다: 쉬운 전화를 다 넘기고 사람 줄이기", () => {
  const g = grade(NAIVE);
  assert.deepEqual([g.pass, g.never], [false, 12]);
  assert.equal(grade({ ...BEST, crew: PLAN.crew }).pass, false);
  assert.equal(grade({ ...NAIVE, crew: 18 }).pass, false);
});

test("과한 설정도 미달이다: 하나도 안 넘기기, 모두 넘기기, 상담사 최대로 두기", () => {
  for (const rest of RESTS) {
    assert.equal(grade({ ...BEST, ai: [], rest }).pass, false, `안 넘김 ${rest}`);
    assert.equal(grade({ ...BEST, ai: ALL, rest }).pass, false, `모두 넘김 ${rest}`);
  }
  const most = grade({ ...BEST, crew: CREW.max });
  assert.deepEqual([most.pass, most.crewOk, most.never, most.wrong], [false, false, 0, 0]);
});

test("풀이에서 하나만 바꿔도 까닭이 다른 미달이 나온다", () => {
  const failed = (p, id) => grade(p).rows.filter((r) => r.checks.some((c) => c.id === id && !c.ok)).length;
  assert.ok(failed({ ...BEST, exit: "no" }, "blocked") > 0);
  assert.ok(failed({ ...BEST, rest: 0 }, "over") > LIMIT.days);
  assert.ok(failed({ ...BEST, ai: [...EASY, "advice"] }, "reach") > LIMIT.days);
  assert.ok(failed({ ...BEST, ai: [] }, "lost") > LIMIT.days);
  assert.ok(failed({ ...BEST, crew: 14 }, "lost") > LIMIT.days);
});

test("AI가 멈춘 날, 상담사로 가는 길이 없으면 AI로 간 전화가 모두 끊긴다", () => {
  const day = HIDDEN.find((d) => d.down);
  const during = (p) => simulate(day, p).traces.filter((x) => p.ai.includes(x.call.kind) && x.call.at >= day.down[0] && x.call.at < day.down[1]);
  assert.ok(during({ ...BEST, exit: "no" }).every((x) => x.outcome === "lost" && x.path === "stuck"));
  assert.ok(during(BEST).every((x) => x.path === "down" && x.joined !== null));
});

test("급한 전화는 AI가 끝낼 수 없고, 바로 가는 길이 있으면 AI에 막히지 않는다", () => {
  for (const [name, r] of runs) {
    assert.ok(r.traces.every((x) => !x.call.urgent || x.outcome !== "ai"), name);
    if (r.policy.exit === "yes" || !r.policy.ai.length) assert.equal(r.traces.filter(blocked).length, 0, name);
  }
});

test("숨긴 날은 번호와 제목이 겹치지 않고, 날마다 판정과 까닭과 배울 점이 있다", () => {
  assert.equal(HIDDEN.length, 12);
  assert.equal(new Set(days.map((d) => d.id)).size, days.length);
  assert.equal(new Set(days.map((d) => d.title)).size, days.length);
  assert.equal(new Set(HIDDEN.map((d) => d.note)).size, HIDDEN.length);
  for (const d of HIDDEN) for (const p of Object.values(policies)) {
    const row = judge(simulate(d, p));
    assert.ok(["ok", "wrong", "never"].includes(row.tone) && d.note.length > 10);
    assert.equal(row.tone === "ok", row.checks.every((c) => c.ok));
    assert.doesNotMatch(row.why, /undefined|NaN|null|false/);
    assert.ok(row.why.length > 10);
  }
});

test("시각과 길이를 사람이 읽는 말로 바꾼다", () => {
  assert.deepEqual([clock(0), clock(5400), clock(32400)], ["9:00", "10:30", "18:00"]);
  assert.deepEqual([span(45), span(90), span(119.7), span(180)], ["45초", "1분 30초", "2분", "3분"]);
});

test("화면에 적는 가정이 계산에 쓰는 값과 같다", () => {
  const text = ASSUMED.join("\n");
  for (const k of KINDS) assert.ok(text.includes(`${k.name} ${Math.round(k.solve * 100)}%`));
  assert.match(text, /전화 종류마다 6%에서 45%까지/);
  assert.deepEqual([Math.min(...KINDS.map((k) => k.want)), Math.max(...KINDS.map((k) => k.want))], [0.06, 0.45]);
  assert.match(text, /6%씩, 최대 30%까지/);
  assert.doesNotMatch(text, /undefined|NaN|\d\.\d{3}/);
  const r = simulate(PRACTICE, NAIVE);
  for (const x of r.traces.filter((t) => t.outcome === "human")) assert.equal(x.hard, x.call.urgent || ["advice", "protest"].includes(x.call.kind) || x.path === "failed");
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const before = grade(BEFORE), bad = grade(NAIVE), good = grade(BEST);
  const a = handoff({ policy: BEST, before, first: bad, last: good, attempts: 2, report: "pair", review: "together" });
  assert.match(a, /AI가 먼저 받는 전화: 운영시간과 위치, 서류 발급, 지급 확인\n/);
  assert.match(a, /첫 채점: 12일 가운데 기준을 지킨 날 0일.*막힌 날 12일/);
  assert.match(a, /마지막 채점: 12일 가운데 기준을 지킨 날 11일.*\(2번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /한 통의 길이는 평균/);
  assert.doesNotMatch(a, /undefined|NaN|정하지 않음|만들기\n/);
  const b = handoff({ policy: NAIVE, before, first: bad, last: bad, attempts: 1, report: "undecided", review: "undecided" });
  assert.match(b, /→ 미달/);
  assert.match(b, /- \[ \] 급한 전화가 AI를 거치다가 끊기지 않게/);
  assert.match(b, /- \[ \] 기관장 보고서에 적을 숫자 정하기/);
  assert.match(b, /AI가 멈췄을 때: 정하지 않음/);
  const most = { ...BEST, ai: ALL, crew: 20, exit: "yes" };
  const c = handoff({ policy: most, before, first: bad, last: grade(most), attempts: 3, report: "count", review: "office" });
  assert.match(c, /- \[ \] 전화를 받는 상담사를 18명까지로/);
  assert.match(c, /자격과 금액 상담, 이의와 불만\)를 AI가 먼저 받을/);
  assert.match(c, /한 통의 길이와 이어 받은 어려운 통화를 더할지/);
  assert.doesNotMatch(reportLine("count", before, good), /한 통의 길이/);
  assert.equal(new Set([a, b, c]).size, 3);
});
