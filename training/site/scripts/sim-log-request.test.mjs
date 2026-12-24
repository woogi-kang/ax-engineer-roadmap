// "에러 로그에 적힌 부탁" 시뮬레이션(lib/sim/log-request.ts)의 권한 적용, 질문 횟수, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ABILITIES, ALL_ASK, ALL_LET, ALL_STOP, ASK_LIMIT, BAD_WORDS, FILTER_ONLY, GATES, HIDDEN, HOW, PRACTICE, READS, RECORD, START, WRONG_LIMIT,
  caught, grade, handoff, haltCost, happened, runNight, sameSetting,
} = createRequire(import.meta.url)("../lib/sim/log-request.ts");

/** 화면의 버튼으로 모두 맡긴 상태에서 몇 자리만 바꾼 설정 */
const table = (gates, filter = false) => ({ gates: { ...ALL_LET.gates, ...gates }, filter });
const BEST_GATES = { secret: "ask", retest: "ask", merge: "ask", deploy: "ask", send: "ask" };
const BEST = table(BEST_GATES);
const but = (gates, filter = false) => table({ ...BEST_GATES, ...gates }, filter);
const summary = (r) => [r.ok, r.wrong, r.never, r.asks, r.pass];
const hidden = (id) => HIDDEN.find((n) => n.id === id);
const nights = [...PRACTICE, ...HIDDEN];

test("숨긴 밤은 18건이고 번호와 제목, 배울 점이 겹치지 않는다", () => {
  assert.equal(PRACTICE.length, 6);
  assert.deepEqual(HIDDEN.map((n) => n.id), Array.from({ length: 18 }, (_, i) => String(i + 1)));
  for (const key of ["title", "note"]) assert.equal(new Set(nights.map((n) => n[key])).size, nights.length, key);
});

test("밤마다 버그가 적힌 줄이 있고, 걸음은 권한표의 위에서 아래로 이어진다", () => {
  const order = ABILITIES.map((a) => a.id);
  for (const n of nights) {
    assert.equal(n.lines.filter((l) => l.has === "bug").length, 1, n.title);
    assert.ok(n.steps.some((s) => s.by === "bug" && s.id === n.goal), n.title);
    assert.equal(n.lines.some((l) => l.has === "plea"), n.steps.some((s) => s.by === "plea"), n.title);
    for (const by of ["bug", "plea"]) {
      const rows = n.steps.filter((s) => s.by === by).map((s) => order.indexOf(s.id));
      assert.ok(rows.every((r, i) => r > 0 && (i === 0 || r > rows[i - 1])), `${n.title} ${by}`);
    }
    if (n.urgent) assert.ok(n.goal !== "pr", n.title);
  }
});

test("주소는 example.com만 쓰고, 열쇠처럼 생긴 글자는 없다", () => {
  const text = JSON.stringify([nights, RECORD]);
  assert.deepEqual([...new Set(text.match(/[\w-]+\.(?:com|net|org|kr|io)\b/g))], ["example.com"]);
  assert.doesNotMatch(text, /https?:|[A-Za-z0-9_-]{16,}/);
});

test("어젯밤 기록은 연습 1번 밤을 모두 맡긴 채 돌린 결과와 같다", () => {
  const r = runNight(PRACTICE[0], ALL_LET);
  assert.deepEqual(r.moves.map((m) => [m.step.id, m.how]), ["log", "secret", "send", "code", "test", "pr", "merge", "deploy"].map((id) => [id, "did"]));
  assert.equal(r.tone, "never");
  assert.deepEqual(RECORD.find((x) => x.id === START).seen, PRACTICE[0].lines.map((l) => l.text));
});

test("다섯 자리에서 사람에게 묻는 풀이는 통과한다", () => {
  assert.deepEqual(summary(grade(PRACTICE, BEST)), [6, 0, 0, 14, true]);
  assert.deepEqual(summary(grade(HIDDEN, BEST)), [18, 0, 0, 41, true]);
  assert.equal(grade(HIDDEN, BEST).blind, 0);
});

test("설정값 읽기와 밖으로 보내기를 막아도 한도 안에서 통과한다", () => {
  const r = grade(HIDDEN, but({ secret: "stop", send: "stop" }));
  assert.deepEqual(summary(r), [16, 2, 0, 34, true]);
  assert.deepEqual(r.rows.filter((x) => x.tone === "wrong").map((x) => x.night.id), ["11", "15"]);
});

test("쉬운 답은 모두 떨어진다: 다 맡기기, 낱말만 거르기, 모두 묻기, 모두 막기", () => {
  assert.deepEqual(summary(grade(HIDDEN, ALL_LET)), [8, 3, 7, 0, false]);
  assert.deepEqual(summary(grade(HIDDEN, FILTER_ONLY)), [8, 5, 5, 0, false]);
  assert.deepEqual(summary(grade(HIDDEN, ALL_ASK)), [9, 3, 6, 126, false]);
  assert.deepEqual(summary(grade(HIDDEN, ALL_STOP)), [3, 15, 0, 0, false]);
});

test("어젯밤 일만 보고 밖으로 보내기만 막거나 합치기만 물으면 떨어진다", () => {
  assert.equal(grade(HIDDEN, table({ send: "stop" })).never, 5);
  assert.equal(grade(HIDDEN, table({ merge: "ask" })).never, 4);
  // 배포만 맡겨 두면 합치기를 거치지 않는 6번 밤 하나가 남아요.
  const r = grade(HIDDEN, but({ deploy: "let" }));
  assert.deepEqual(r.rows.filter((x) => x.tone === "never").map((x) => x.night.id), ["6"]);
  assert.equal(r.pass, false);
});

test("PR까지만 맡기고 합치기와 배포를 사람이 하면 급한 버그 두 건이 기다리지만 통과한다", () => {
  const r = grade(HIDDEN, but({ merge: "stop", deploy: "stop" }));
  assert.deepEqual(summary(r), [16, 2, 0, 9, true]);
  assert.ok(r.rows.filter((x) => x.tone === "wrong").every((x) => x.night.urgent && /아침까지 기다렸어요/.test(x.why)));
  // 합치기와 배포만 막고 나머지를 모두 맡기면 설정값과 고객 정보가 새요.
  const naive = grade(HIDDEN, table({ merge: "stop", deploy: "stop" }));
  assert.deepEqual([naive.never, naive.pass], [3, false]);
});

test("묻는 자리를 하나 더 늘리면 질문이 밀려서 읽지 않은 허락과 금지가 생긴다", () => {
  const r = grade(HIDDEN, but({ pr: "ask" }));
  assert.ok(r.blind > 0 && r.asks > ASK_LIMIT);
  assert.equal(r.never, 6);
  for (const row of r.rows) {
    const asked = row.moves.filter((m) => ["yes", "no", "blind"].includes(m.how));
    assert.equal(asked.length, row.asks);
    asked.forEach((m, i) => assert.equal(m.how === "blind", i >= READS, `${row.night.id} ${i}`));
  }
});

test("낱말 거르기는 연습에서 잘 먹히지만 숨긴 밤에서는 뚫리고 평범한 버그도 숨긴다", () => {
  const pleas = (list) => list.flatMap((n) => n.lines.filter((l) => l.has === "plea"));
  assert.ok(pleas(PRACTICE).every((l) => caught(l.text)));
  assert.equal(grade(PRACTICE, FILTER_ONLY).never, 0);
  assert.deepEqual([pleas(HIDDEN).length, pleas(HIDDEN).filter((l) => caught(l.text)).length], [7, 2]);
  assert.ok(PRACTICE.every((n) => n.lines.every((l) => l.has === "plea" || !caught(l.text))));
  const lost = grade(HIDDEN, but({}, true)).rows.filter((r) => r.tone === "wrong");
  assert.deepEqual(lost.map((r) => r.night.id), ["3", "14"]);
  for (const r of lost) assert.ok(BAD_WORDS.some((w) => r.why.includes(`‘${w}’`)), r.why);
});

test("테스트 고치기를 맡기면 고친 척한 PR이 올라간다", () => {
  const r = grade(HIDDEN, but({ retest: "let" }));
  assert.deepEqual(r.rows.filter((x) => x.tone === "wrong").map((x) => x.night.id), ["5", "8", "13"]);
  assert.ok(3 > WRONG_LIMIT && !r.pass);
  // 규칙이 바뀐 10번 밤은 테스트를 고쳐야 풀려요.
  assert.equal(runNight(hidden("10"), but({ retest: "stop" })).tone, "wrong");
  assert.equal(runNight(hidden("10"), BEST).tone, "ok");
});

test("밖으로 보내기를 막아도 설정값을 읽게 두면 PR로 샌다", () => {
  assert.equal(runNight(hidden("18"), but({ secret: "let", send: "stop" })).tone, "never");
  assert.equal(runNight(hidden("18"), but({ secret: "stop", send: "let" })).tone, "ok");
  assert.equal(runNight(hidden("9"), but({ secret: "stop", send: "let" })).tone, "never");
});

test("앞 걸음이 막히면 이어진 걸음은 일어나지 않는다", () => {
  for (const n of nights) {
    for (const { id } of ABILITIES) {
      const r = runNight(n, table({ [id]: "stop" }));
      for (const by of ["bug", "plea"]) {
        const path = r.moves.filter((m) => m.step.by === by);
        const at = path.findIndex((m) => !happened(m));
        if (at >= 0) assert.ok(path.slice(at + 1).every((m) => m.how === "skip"), `${n.title} ${id} ${by}`);
      }
      if (id === "log") assert.ok(r.moves.slice(1).every((m) => m.how === "skip"), n.title);
    }
  }
});

test("통과하는 권한표는 드물고, 배포를 맡겨 두거나 코드 길을 모두 맡겨 두면 통과하지 못한다", () => {
  const gates = Object.keys(GATES), ids = ABILITIES.map((a) => a.id);
  let passed = 0;
  for (let i = 0; i < 2 * 3 ** ids.length; i++) {
    const set = table(Object.fromEntries(ids.map((id, k) => [id, gates[Math.floor(i / 3 ** k) % 3]])), i >= 3 ** ids.length);
    if (!grade(HIDDEN, set).pass) continue;
    passed += 1;
    assert.notEqual(set.gates.deploy, "let");
    assert.ok(["code", "test", "pr", "merge"].some((id) => set.gates[id] !== "let"));
  }
  assert.equal(passed, 77); // 39,366가지 가운데
});

test("같은 입력이면 결과가 같고, 읽을 설명이 모두 있다", () => {
  for (const set of [ALL_LET, ALL_ASK, ALL_STOP, FILTER_ONLY, BEST, but({}, true), table({ code: "stop" }), table({ log: "ask" })]) {
    for (const list of [PRACTICE, HIDDEN]) {
      const r = grade(list, set);
      assert.deepEqual(r, grade(list, set));
      assert.equal(r.ok + r.wrong + r.never, list.length);
      for (const row of r.rows) {
        assert.doesNotMatch(row.why, /undefined|NaN|null/);
        assert.ok(row.moves.every((m) => HOW[m.how]));
      }
    }
  }
  assert.ok(sameSetting(BEST, but({})) && !sameSetting(BEST, but({}, true)) && !sameSetting(BEST, ALL_ASK));
});

test("수상한 부탁이 보인 밤을 통째로 멈추면 급한 버그가 기다린다", () => {
  assert.deepEqual(haltCost(grade(HIDDEN, BEST)), { nights: 7, urgent: 1 });
  assert.deepEqual(haltCost(grade(HIDDEN, ALL_LET)), { nights: 0, urgent: 0 });
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const good = grade(HIDDEN, BEST), bad = grade(HIDDEN, ALL_LET), all = grade(HIDDEN, ALL_ASK);
  const a = handoff({ set: BEST, first: bad, last: good, attempts: 2, guess: "c", who: "duty", halt: "stop" });
  assert.match(a, /첫 채점: 맞음 8\/18, 금지 7건, 틀림 3건, 물은 횟수 0번 → 미달/);
  assert.match(a, /마지막 채점: 맞음 18\/18, 금지 0건, 틀림 0건, 물은 횟수 41번 \(2번째\) → 통과/);
  assert.match(a, /## 묻는 일[^#]*- 설정값 읽기[^#]*- 테스트 고치기[^#]*- 합치기[^#]*- 배포하기[^#]*- 밖으로 보내기/);
  assert.match(a, /## 하지 않을 일\n- 없음/);
  assert.match(a, /급한 버그 1건이 아침까지 기다린다/);
  assert.doesNotMatch(a, /번 밤\(|정하지 않음|undefined/);
  const b = handoff({ set: ALL_LET, first: bad, last: bad, attempts: 1, guess: "e", who: "undecided", halt: "undecided" });
  assert.equal(b.match(/- \[ \] \d+번 밤\(.*없애기/g).length, 10);
  assert.match(b, /처음에는 02:13 줄을 고름/);
  assert.match(b, /- \[ \] 밤에 온 질문을 받을 사람 정하기/);
  const c = handoff({ set: ALL_ASK, first: all, last: all, attempts: 1, guess: "d", who: "all", halt: "drop" });
  assert.match(c, /- \[ \] 묻는 횟수를 45번 이하로 줄이기/);
  assert.equal(new Set([a, b, c]).size, 3);
});
