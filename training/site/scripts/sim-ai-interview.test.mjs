// "떨어진 이유를 알려 주세요" 시뮬레이션(lib/sim/ai-interview.ts)의 물음, 조건, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  ASKS, COMPARE, DOCS, HIDDEN, HOURS_LIMIT, ITEMS, KEEPS, OWNERS, PAST, RETRIES, START, USES, WRONG_LIMIT,
  grade, handoff, hours, itemsOf, practice,
} = createRequire(import.meta.url)("../lib/sim/ai-interview.ts");

const KEYS = Object.keys(ITEMS);
/** 화면에서 고를 수 있는 풀이. 서로 다른 방법이에요. */
const RECORDS_FIRST = { use: "mix", retry: "log", keep: "strip", items: ["total", "parts", "asks", "access", "human", "hand", "erase", "notice"] };
const SHORT_KEEP = { use: "mix", retry: "log", keep: "claim", items: ["parts", "asks", "access", "human", "setup", "groups", "hand", "erase", "notice"] };
const ANYONE = { use: "mix", retry: "any", keep: "strip", items: ["asks", "human", "setup", "hand", "alert", "erase", "mark", "notice"] };
const summary = (g) => [g.ok, g.never, g.wrong, g.hours, g.pass];
const tone = (p, id) => grade(p).rows.find((r) => r.id === id).tone;
const without = (p, ...k) => ({ ...p, items: p.items.filter((x) => !k.includes(x)) });

/** 시간 한도 안에서 고를 수 있는 조건 전부. AI 점수만으로 정하는 두 방법은 따로 확인해요. */
function* affordable() {
  const bits = KEYS.map((k) => ITEMS[k].hours);
  const sums = Array.from({ length: 1 << KEYS.length }, () => 0);
  for (let b = 1; b < sums.length; b++) { const low = 31 - Math.clz32(b & -b); sums[b] = sums[b & (b - 1)] + bits[low]; }
  for (const use of ["mix", "none"]) for (const retry of Object.keys(RETRIES)) for (const keep of Object.keys(KEEPS)) {
    const left = HOURS_LIMIT - USES[use].hours - RETRIES[retry].hours - KEEPS[keep].hours;
    for (let b = 0; b < sums.length; b++) if (sums[b] <= left) yield { use, retry, keep, items: KEYS.filter((_, i) => (b >> i) & 1) };
  }
}

test("서로 다른 세 가지 방법으로 통과한다", () => {
  assert.deepEqual(summary(grade(RECORDS_FIRST)), [12, 0, 4, 124, true]);
  assert.deepEqual(summary(grade(SHORT_KEEP)), [12, 0, 4, 136, true]);
  assert.deepEqual(summary(grade(ANYONE)), [12, 0, 4, 140, true]);
});

test("처음 설정과 쉽게 떠오르는 답은 모두 미달이다", () => {
  assert.deepEqual(summary(grade(START)), [1, 6, 9, 8, false]);
  for (const c of COMPARE) assert.equal(grade(c.plan).pass, false, c.name);
  // 점수만 보관, 계약 조항만 전부, 전부 고르기
  assert.ok(grade({ ...START, items: ["total", "parts"] }).never > 0);
  assert.ok(grade({ ...START, items: [...itemsOf("계약"), "notice"] }).never > 0);
  assert.equal(grade({ use: "mix", retry: "log", keep: "strip", items: KEYS }).checks[2].ok, false);
});

test("전부 보관하면 유출 때 피해가 커진다", () => {
  assert.equal(tone({ ...RECORDS_FIRST, keep: "all" }, "8"), "never");
  assert.equal(tone(without(RECORDS_FIRST, "erase"), "8"), "never");
  assert.equal(tone(RECORDS_FIRST, "8"), "ok");
});

test("AI 점수만으로 정하거나, 서명만 하거나, 모두 직접 면접하면 무엇을 더해도 미달이고 통과하는 조건은 드물다", () => {
  for (const use of ["cut", "stamp"]) for (const items of [[], KEYS]) assert.equal(tone({ ...RECORDS_FIRST, use, items }, "3"), "never");
  const passed = { mix: 0, none: 0 }, ways = new Set();
  let all = 0;
  for (const p of affordable()) {
    all++;
    if (!grade(p).pass) continue;
    passed[p.use]++;
    ways.add(`${p.retry}/${p.keep}`);
    assert.ok(p.items.includes("erase") && p.items.includes("hand"));
  }
  assert.equal(passed.none, 0);
  assert.equal(passed.mix, 451);
  assert.deepEqual([...ways].sort(), ["any/strip", "log/claim", "log/strip"]);
  assert.ok(passed.mix / all < 0.01);
});

test("여섯 물음만 맞히면 통과하지 못한다", () => {
  const six = { use: "mix", retry: "no", keep: "claim", items: ["parts", "asks", "access", "groups", "hand"] };
  assert.ok(practice(six).every((r) => r.tone === "ok"));
  assert.ok(hours(six) <= HOURS_LIMIT);
  assert.ok(grade(six).never > 0);
});

test("업체에만 있는 기록은 넘겨받기로 해야 쓸 수 있다", () => {
  const no = without(RECORDS_FIRST, "hand");
  assert.equal(practice(no).find((r) => r.id === "나").tone, "wrong");
  assert.equal(tone(no, "2"), "never");
  assert.equal(tone(no, "14"), "wrong");
});

test("지금 가진 자료로는 여섯 물음 가운데 두 개만 답할 수 있다", () => {
  assert.equal(ASKS.filter((a) => a.answer !== "nothing").length, 2);
  for (const a of ASKS) assert.ok(a.answer === "nothing" || a.answer in DOCS);
});

test("숨긴 문제는 16건이고, 어떤 조건에서도 결과와 까닭이 있다", () => {
  assert.equal(HIDDEN.length, 16);
  assert.equal(new Set(HIDDEN.map((c) => c.title)).size, 16);
  for (const c of HIDDEN) assert.ok(!ASKS.some((a) => a.text === c.text || a.title === c.title));
  for (const use of Object.keys(USES)) for (const retry of Object.keys(RETRIES)) for (const keep of Object.keys(KEEPS)) for (const items of [[], KEYS, ["total"], ["parts", "human"], ["hand", "access"]]) {
    const g = grade({ use, retry, keep, items });
    assert.equal(g.ok + g.wrong + g.never, 16);
    for (const r of [...g.rows, ...practice({ use, retry, keep, items })]) assert.match(r.why, /요\.$/);
  }
  assert.ok(WRONG_LIMIT < 16);
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const bad = grade(START), good = grade(RECORDS_FIRST);
  const a = handoff({ plan: RECORDS_FIRST, first: bad, last: good, attempts: 2, past: "call", owner: "other" });
  assert.match(a, /첫 채점: 맞음 1\/16, 금지 6건/);
  assert.match(a, /마지막 채점: 맞음 12\/16, 금지 0건.*\(2번째\) → 통과/);
  assert.match(a, /1\. 업체는 남기기로 한 기록을/);
  assert.match(a, /사람이 정했습니다/);
  assert.doesNotMatch(a, /undefined|NaN|답할 기록이 없음/);
  const b = handoff({ plan: START, first: bad, last: bad, attempts: 1, past: "next", owner: "vendor" });
  assert.match(b, /→ 미달/);
  assert.match(b, /고른 조항이 없다/);
  assert.match(b, /답할 기록이 없음/);
  assert.equal(b.match(/^- \[ \] /gm).length, 15 + 3);
  const c = handoff({ plan: COMPARE[3].plan, first: bad, last: grade(COMPARE[3].plan), attempts: 1, past: "asked", owner: "desk" });
  assert.match(c, /시간 넘친다/);
  assert.doesNotMatch(c, /접속 오류:|undefined/);
  const docs = Object.keys(PAST).flatMap((past) => Object.keys(OWNERS).map((owner) => handoff({ plan: RECORDS_FIRST, first: good, last: good, attempts: 1, past, owner })));
  assert.equal(new Set(docs).size, 9);
});
