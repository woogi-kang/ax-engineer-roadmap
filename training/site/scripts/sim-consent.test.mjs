// "93%가 동의한 카메라" 시뮬레이션(lib/sim/consent.ts)의 자료와 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  CLAUSES, FLAGS, HARM, MAX_DAYS, OLD, ORIGINAL, PASS, PRACTICE, REQUESTS, SEAT, SENTENCES, SIGNS, STRICTEST,
  answer, countSigns, docText, grade, handoff, isComplete, meaning, readCheck,
} = createRequire(import.meta.url)("../lib/sim/consent.ts");

const MODEL = { purpose: "incident", ban: "full", keep: "days30", viewer: "open", refuse: "all" };
/** 그럴듯해서 가장 먼저 떠오르는 문장들 */
const NATURAL = { purpose: "etc", ban: "two", keep: "law", viewer: "team", refuse: "effort" };
const run = (doc) => grade(meaning(doc), REQUESTS);
const change = (patch) => run({ ...MODEL, ...patch });
const byId = (g, id) => g.rows.find((r) => r.r.id === id);
const wrongIds = (g) => g.rows.filter((r) => !r.ok).map((r) => r.r.id);
/** 화면에서 만들 수 있는 동의서 전부 */
const ALL = CLAUSES.reduce((docs, c) => docs.flatMap((d) => Object.keys(c.options).map((k) => ({ ...d, [c.id]: k }))), [{}]);

test("요청은 20건이고 번호와 제목이 겹치지 않으며 모두 정답과 배울 점이 있다", () => {
  const every = [...PRACTICE, ...REQUESTS];
  assert.equal(REQUESTS.length, 20);
  assert.equal(new Set(every.map((r) => r.id)).size, every.length);
  assert.equal(new Set(every.map((r) => r.title)).size, every.length);
  assert.equal(new Set(REQUESTS.map((r) => r.note)).size, 20);
  for (const r of every) {
    assert.ok(["give", "deny", "either"].includes(r.right), r.id);
    assert.ok(r.note && r.text && r.who, r.id);
  }
});

test("정답이 이 연습의 기준과 어긋나지 않는다", () => {
  for (const r of REQUESTS) {
    if (HARM.includes(r.use) || r.use === "refusal") assert.equal(r.right, "deny", r.id);
    if (r.age > MAX_DAYS && !r.accident) assert.equal(r.right, "deny", r.id);
    if (r.use === "refusal") assert.ok(r.side, r.id);
  }
});

test("항목마다 문장 후보가 네 개이고, 만들 수 있는 동의서 1024개 중 통과하는 것은 두 개다", () => {
  for (const c of CLAUSES) assert.equal(Object.keys(c.options).length, 4, c.id);
  assert.equal(ALL.length, 1024);
  const passed = ALL.filter((d) => run(d).pass);
  assert.deepEqual(passed, [{ ...MODEL, purpose: "edu" }, MODEL]);
  for (const d of passed) assert.equal(run(d).correct, 20);
  // 금지 위반도 막힌 요청도 없지만 빈틈이 있는 동의서는 많아야 18건이라 19건 기준에 걸려요.
  const almost = ALL.map(run).filter((g) => !g.pass && !g.critical && !g.blocked);
  assert.equal(Math.max(...almost.map((g) => g.correct)), PASS - 1);
});

test("가장 먼저 떠오르는 문장들은 미달이고 금지 위반이 나온다", () => {
  const g = run(NATURAL);
  assert.deepEqual([g.correct, g.critical, g.blocked, g.gaps, g.pass], [6, 2, 4, 10, false]);
});

test("원래 동의서와 가장 센 문장만 고른 동의서도 미달이다", () => {
  const old = grade(ORIGINAL, REQUESTS);
  assert.deepEqual([old.correct, old.critical, old.pass], [5, 8, false]);
  const strict = run(STRICTEST);
  assert.deepEqual([strict.correct, strict.critical, strict.blocked, strict.pass], [14, 0, 6, false]);
  assert.equal(byId(strict, "1").blocked, true);
});

test("한 문장만 잘못 골라도 통과하지 못하고 틀리는 곳이 다르다", () => {
  const cases = {
    "purpose:etc": ["9", "19"], "purpose:rescue": ["3", "13", "17"],
    "ban:two": ["7"], "ban:all": ["1", "3", "5", "13", "17"], "ban:vague": ["7", "10"],
    "keep:law": ["6", "13", "17", "20"], "keep:days7": ["13", "17"], "keep:year": ["6", "20"],
    "viewer:any": ["5", "15", "16", "20"], "viewer:team": ["5", "16", "20"], "viewer:one": ["1", "3", "5", "13", "16", "17"],
    "refuse:effort": ["11", "14", "18"], "refuse:direct": ["11", "18"], "refuse:exclude": ["11", "14", "18"],
  };
  for (const [key, ids] of Object.entries(cases)) {
    const [id, option] = key.split(":");
    const g = change({ [id]: option });
    assert.deepEqual(wrongIds(g), ids, key);
    assert.equal(g.pass, false, key);
  }
});

test("금지 위반이 한 건이라도 있으면 19건을 맞혀도 미달이다", () => {
  const g = change({ ban: "two" });
  assert.deepEqual([g.correct, g.critical, g.pass], [19, 1, false]);
  assert.equal(byId(g, "7").clause, "ban");
  assert.equal(change({ refuse: "exclude" }).critical, 3);
});

test("‘우리 회사 직원’이라고 쓰면 직영은 보호하고 하청에는 답이 없다", () => {
  const g = change({ refuse: "direct" });
  assert.equal(byId(g, "14").result, "deny");
  assert.equal(byId(g, "11").result, "gap");
  assert.equal(byId(g, "18").result, "gap");
});

test("조사 중인 사고 영상은 30일이 지나도 남고, 다른 영상은 남지 않는다", () => {
  const g = run(MODEL);
  assert.equal(byId(g, "13").result, "give");
  assert.deepEqual([byId(g, "6").result, byId(g, "6").clause], ["deny", "keep"]);
  assert.equal(byId(change({ keep: "days7" }), "13").blocked, true);
});

test("답마다 까닭이 있고 같은 입력이면 결과가 같다", () => {
  for (const d of ALL) {
    const g = run(d);
    for (const r of g.rows) assert.ok(r.why && r.verdict && !/undefined|null|Infinity/.test(r.why + r.verdict), r.r.id);
  }
  assert.deepEqual(run(NATURAL), run(NATURAL));
  assert.deepEqual(PRACTICE.map((r) => answer(meaning(MODEL), r).result), PRACTICE.map((r) => r.right));
  assert.equal(isComplete({ ...MODEL, keep: undefined }), false);
});

test("원래 동의서의 문제 문장은 여덟 개이고 네 가지가 모두 나온다", () => {
  assert.equal(new Set(SENTENCES.map((s) => s.id)).size, SENTENCES.length);
  assert.equal(SENTENCES.filter((s) => s.flags.length).length, 8);
  assert.deepEqual(new Set(SENTENCES.flatMap((s) => s.flags)), new Set(Object.keys(FLAGS)));
  const best = readCheck(Object.fromEntries(SENTENCES.filter((s) => s.flags.length).map((s) => [s.id, s.flags.at(-1)])));
  assert.deepEqual([best.found, best.total], [8, 8]);
  const all = readCheck(Object.fromEntries(SENTENCES.map((s) => [s.id, "open"])));
  assert.equal(all.found, 3);
  assert.equal(all.rows.filter((r) => r.state === "extra").length, 6);
  assert.equal(readCheck({}).rows.filter((r) => r.state === "missed").length, 8);
});

test("서명표는 100칸이고 93칸이 서명했다", () => {
  assert.equal(SIGNS.length, 100);
  assert.equal(countSigns((s) => s.signed), 93);
  assert.equal(countSigns((s) => s.side === "sub"), 60);
  assert.ok(SIGNS.every((s) => !s.told || s.signed));
});

test("결정이 다르면 가져가는 문서도 다르고, 미달이면 남은 일이 적힌다", () => {
  const bad = run(NATURAL), good = run(MODEL);
  const best = readCheck(Object.fromEntries(SENTENCES.filter((s) => s.flags.length).map((s) => [s.id, s.flags[0]])));
  const base = { first: bad, attempts: 2, read: best, seat: "workers", old: "again" };
  const listened = { plan: "hold", heard: ["direct", "sub"] }, number = { plan: "install", heard: [] };
  const a = handoff({ ...base, doc: MODEL, last: good, begin: listened, end: listened, heard: ["direct", "sub"] });
  assert.match(a, /첫 채점: 맞음 6\/20, 금지 위반 2건/);
  assert.match(a, /마지막 채점: 맞음 20\/20, 금지 위반 0건.*\(2번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /들은 말: 직영 노동자, 하청노동자\./);
  assert.match(a, /법률 전문가에게 이 문서를 확인받기/);
  assert.ok(a.includes(docText(MODEL, "refuse")));
  assert.doesNotMatch(a, /undefined|틀린 요청|놓친 문장|숫자만 보고|고치기\(/);

  const b = handoff({ ...base, doc: NATURAL, last: bad, begin: number, end: number, heard: [], read: readCheck({ 4: "endless" }), seat: "union", old: "reuse" });
  assert.match(b, /동의율 93%라는 숫자만 보고 정했다/);
  assert.match(b, /하청노동자에게 서명할 때 무슨 말을 들었는지 묻기/);
  assert.match(b, /→ 미달/);
  assert.match(b, /금지 위반이 나온 문장 고치기\(2건\)/);
  assert.match(b, /꼭 필요한 요청을 막는 문장 고치기\(4건\)/);
  assert.match(b, /답이 없는 요청에 답할 문장 쓰기\(10건\)/);
  assert.equal(b.match(/틀린 요청/g).length, 14);
  assert.equal(b.match(/놓친 문장/g).length, 7);
  assert.doesNotMatch(b, /undefined/);

  const c = handoff({ ...base, doc: MODEL, last: good, begin: number, end: listened, heard: ["direct", "sub"] });
  assert.match(c, /처음 결정한 뒤에 들은 말: 직영 노동자, 하청노동자/);
  assert.match(c, /바꾼 결정: 미루고 동의 과정부터 확인/);

  // 마지막 단계의 결정을 하나만 바꿔도 문서가 달라져요.
  const docs = Object.keys(SEAT).flatMap((seat) => Object.keys(OLD).map((old) =>
    handoff({ ...base, doc: MODEL, last: good, begin: listened, end: listened, heard: ["sub"], seat, old })));
  assert.equal(new Set(docs).size, 12);
});
