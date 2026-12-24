// "서명란에 누구 이름을 쓰나" 시뮬레이션(lib/sim/coa-check.ts)의 글자 읽기, 판정, 채점, 문서를 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  COMPARE, FIELDS, HIDDEN, LIMIT, OPTIONS, PRACTICE, START, TODAY,
  aiText, blank, check, grade, handoff, lotKey, missedLines, noEvidence, personLimit, readDate, readNumber, settingKey, specText,
} = createRequire(import.meta.url)("../lib/sim/coa-check.ts");

const RULE = { assay: "rule", water: "rule", metal: "rule", expiry: "rule", lot: "rule", remark: "ai" };
/** 화면의 고르기와 체크 상자만으로 만들 수 있는 풀이 */
const BEST = { who: RULE, unit: true, date: true, unread: true };
const who = (change) => ({ ...BEST, who: { ...RULE, ...change } });
const score = (g) => [g.never, g.wrong, g.person, g.pass];
const num = (text, base = "%", unit = true) => { const r = readNumber(text, base, unit); return "miss" in r ? r.miss : [r.lo, r.hi]; };
const date = (text) => { const r = readDate(text); return "miss" in r ? r.miss : [r.lo, r.hi]; };
const cut = (text, r) => text.slice(...r.span);
const at = (certs, title) => certs.find((c) => c.title === title);

test("숫자 읽기: 단위를 맞추고, 단위가 없으면 읽지 못했다고 한다", () => {
  assert.deepEqual(num("98.7 %"), [98.7, 98.7]);
  assert.deepEqual(num("0.001 %", "ppm"), [10, 10]);
  assert.deepEqual(num("0.0014 %", "ppm"), [14, 14]);
  assert.deepEqual(num("4 mg/kg", "ppm"), [4, 4]);
  assert.deepEqual(num("500 ppb", "ppm"), [0.5, 0.5]);
  assert.deepEqual(num("1,800 ppm"), [0.18, 0.18]);
  assert.deepEqual(num("985 mg/g"), [98.5, 98.5]);
  assert.match(num("0.3"), /단위/);
});

test("숫자 읽기: 단위 맞추기를 끄면 숫자만 보고 틀린 값을 낸다", () => {
  assert.deepEqual(num("0.0014 %", "ppm", false), [0.0014, 0.0014]);
  assert.deepEqual(num("985 mg/g", "%", false), [985, 985]);
  assert.deepEqual(num("0.3", "%", false), [0.3, 0.3]);
  assert.equal(cut("0.0014 %", readNumber("0.0014 %", "ppm", false)), "0.0014");
  assert.equal(cut("0.0014 %", readNumber("0.0014 %", "ppm", true)), "0.0014 %");
});

test("숫자 읽기: 불검출과 부등호와 NMT는 범위로 읽는다", () => {
  for (const t of ["불검출", "N.D.", "ND", "Not detected"]) assert.deepEqual(num(t, "ppm"), [0, 0], t);
  assert.deepEqual(num("불검출 (검출한계 20 ppm)", "ppm"), [0, 20]);
  assert.deepEqual(num("< 0.5 %"), [0, 0.5]);
  assert.deepEqual(num("NMT 10 ppm", "ppm"), [0, 10]);
  assert.deepEqual(num("10 ppm 이하", "ppm"), [0, 10]);
  assert.deepEqual(num("NLT 99.0 %"), [99, Infinity]);
  assert.equal(cut("약 NMT 10 ppm", readNumber("약 NMT 10 ppm", "ppm", true)), "NMT 10 ppm");
});

test("숫자 읽기: 빈칸, 쉼표 소수점, 두 숫자는 지어내지 않고 읽지 못했다고 한다", () => {
  for (const unit of [true, false]) {
    assert.match(num("", "%", unit), /비어/);
    assert.match(num(" - ", "%", unit), /비어/);
    assert.match(num("0,8 %", "%", unit), /쉼표/);
    assert.match(num("0,800 %", "%", unit), /쉼표|둘 이상/);
    assert.match(num("97.1 % / 99.0 %", "%", unit), /둘 이상/);
    assert.match(num("적합", "%", unit), /숫자가 없/);
  }
});

test("날짜 읽기: 모양이 달라도 같은 날로 읽는다", () => {
  for (const t of ["2027-03-31", "2027.03.31", "2027. 3. 31.", "2027/3/31", "2027년 3월 31일", "20270331", "31-Mar-27", "31 March 2027", "Mar 31, 2027", "31/03/2027", "03/31/2027"]) {
    assert.deepEqual(date(t), [20270331, 20270331], t);
  }
  assert.equal(cut("2027년 3월 31일", readDate("2027년 3월 31일")), "2027년 3월 31일");
});

test("날짜 읽기: 달까지만 있거나 두 가지로 읽히면 범위로, 읽지 못하면 못 읽었다고 한다", () => {
  for (const t of ["02/2028", "2028-02", "2028년 2월", "Feb 2028"]) assert.deepEqual(date(t), [20280201, 20280229], t);
  assert.deepEqual(date("11/09/2026"), [20260911, 20261109]);
  assert.match(date(""), /비어/);
  assert.match(date("31-Feb-27"), /달력/);
  for (const t of ["제조일로부터 24개월", "27.03.31", "미정"]) assert.match(date(t), /읽을 수 없/, t);
});

test("기준과 똑같은 값과 오늘까지인 유효기간은 기준 안이고, 하나만 넘어도 부적합이다", () => {
  const base = at(PRACTICE, "평범한 성적서");
  const run = (text) => check({ ...base, text: { ...base.text, ...text } }, BEST).out;
  assert.deepEqual([run({ assay: "98.0 %" }), run({ assay: "102.0 %" }), run({ water: "0.5 %" }), run({ metal: "10 ppm" }), run({ metal: "0.001 %" }), run({ expiry: TODAY })], Array(6).fill("fit"));
  assert.deepEqual([run({ assay: "97.9 %" }), run({ assay: "102.1 %" }), run({ water: "0.51 %" }), run({ metal: "11 ppm" }), run({ metal: "0.0011 %" }), run({ expiry: "2026-10-11" })], Array(6).fill("unfit"));
  assert.deepEqual([run({ water: "" }), run({ water: "< 1.0 %" }), run({ expiry: "10/2026" }), run({ lot: "" })], Array(4).fill("person"));
});

test("날짜 모양을 맞추지 않으면 글자 순서로 견줘서 지난 날짜를 넘기고 멀쩡한 날짜를 돌려보낸다", () => {
  const base = at(PRACTICE, "평범한 성적서");
  const run = (expiry) => check({ ...base, text: { ...base.text, expiry } }, { ...BEST, date: false }).out;
  assert.deepEqual(["2026.01.31", "31-Mar-26", "2026-09-30"].map(run), ["fit", "fit", "unfit"]);
  assert.deepEqual(["15-Dec-27", "11/2027", "2027-12-15"].map(run), ["unfit", "unfit", "fit"]);
});

test("제조번호는 띄어쓰기와 붙임표를 빼고 견주고, 숫자 순서가 바뀌면 다른 번호다", () => {
  assert.equal(lotKey("LOT C3 2744"), lotKey("C3-2744"));
  assert.equal(lotKey("Batch No. c3-2744"), lotKey("C3-2744"));
  assert.notEqual(lotKey("B12-2743"), lotKey("B12-2734"));
});

test("성적서 번호와 제목이 겹치지 않고, 모든 성적서에 정답과 설명이 있다", () => {
  assert.deepEqual([PRACTICE.length, HIDDEN.length], [12, 40]);
  const all = [...PRACTICE, ...HIDDEN];
  for (const list of [PRACTICE, HIDDEN]) assert.equal(new Set(list.map((c) => c.id)).size, list.length);
  for (const key of ["title", "lot", "note"]) assert.equal(new Set(all.map((c) => c[key])).size, all.length, key);
  for (const c of all) {
    assert.ok(["fit", "unfit", "look"].includes(c.truth) && c.note, c.title);
    assert.equal(c.spot === null, c.truth === "fit", c.title);
    // 만든 날과 유효기간이 앞뒤가 맞고, 오늘보다 뒤에 만든 원료가 없어요.
    const made = readDate(c.made), end = readDate(c.text.expiry);
    assert.ok(made.lo <= 20261012, `${c.title} ${c.made}`);
    if (!("miss" in end)) assert.ok(made.lo < end.lo, c.title);
  }
  for (const t of ["fit", "unfit", "look"]) assert.ok(HIDDEN.filter((c) => c.truth === t).length >= 7, t);
});

test("첫 대조표는 열두 줄 모두 적합인데 네 줄이 적합이 아니다", () => {
  const g = grade(START, PRACTICE);
  assert.ok(g.rows.every((r) => r.out === "fit"));
  assert.deepEqual(g.rows.filter((r) => r.tone === "never").map((r) => r.cert.id), [3, 5, 6, 9]);
  assert.deepEqual(missedLines({ decision: "sign", opened: [3], flags: [3, 1] }).map((c) => c.id), [5, 6, 9]);
});

test("숫자와 날짜는 규칙, 비고는 AI나 사람에게 맡긴 풀이가 통과한다", () => {
  assert.deepEqual(score(grade(BEST, PRACTICE)), [0, 0, 2, true]);
  assert.deepEqual(score(grade(BEST, HIDDEN)), [0, 0, 10, true]);
  assert.deepEqual(score(grade(who({ remark: "person" }), PRACTICE)), [0, 0, 4, true]);
  assert.deepEqual(score(grade(who({ remark: "person" }), HIDDEN)), [0, 0, LIMIT.person, true]);
  assert.equal(personLimit(40), LIMIT.person);
});

test("쉬운 답은 모두 미달이다", () => {
  const [now, ai, rule, person] = COMPARE.map((c) => grade(c.set, HIDDEN));
  assert.deepEqual(score(now), [11, 2, 0, false]);
  assert.deepEqual(score(ai), [8, 2, 4, false]);
  assert.deepEqual(score(rule), [7, 8, 2, false]);
  assert.deepEqual(score(person), [0, 0, 40, false]);
  assert.deepEqual(score(grade(who({ remark: "none" }), HIDDEN)), [3, 0, 6, false]);
  assert.deepEqual(score(grade(who({ remark: "rule" }), HIDDEN)), [2, 0, 8, false]);
});

test("읽는 방법을 하나라도 끄거나, 수분과 중금속과 유효기간과 제조번호를 AI에 맡기면 넘기면 안 되는 성적서가 넘어간다", () => {
  for (const o of OPTIONS) assert.ok(grade({ ...BEST, [o.id]: false }, HIDDEN).never > 0, o.id);
  for (const f of ["water", "metal", "expiry", "lot"]) assert.ok(grade(who({ [f]: "ai" }), HIDDEN).never > 0, f);
  // 제조번호는 연습 12장에서는 드러나지 않아요. 처음 보는 성적서로 채점해야 알아요.
  assert.equal(grade(who({ lot: "ai" }), PRACTICE).pass, true);
  for (const f of ["assay", "water", "metal", "expiry", "lot"]) assert.equal(grade(who({ [f]: "person" }), HIDDEN).person > LIMIT.person, true, f);
});

test("비고에서는 AI가 규칙보다 많이 찾고, 옮긴 글이 원본에 없으면 사람에게 간다", () => {
  const looks = HIDDEN.filter((c) => c.spot === "remark");
  const found = (remark) => looks.filter((c) => check(c, who({ remark })).out === "person").length;
  assert.deepEqual([looks.length, found("ai"), found("rule")], [3, 3, 1]);
  const made = at(HIDDEN, "더운 곳에 있었다는 비고"), r = check(made, BEST).fields.at(-1);
  assert.ok(!made.text.remark.includes(made.ai.remark));
  assert.deepEqual([r.out, r.span], ["person", null]);
  assert.match(r.why, /원본에 없어요/);
});

test("규칙은 정답을 보지 않는다: 정답을 바꿔도 판정이 같다", () => {
  for (const c of [...PRACTICE, ...HIDDEN]) for (const set of [BEST, ...COMPARE.map((x) => x.set)]) {
    assert.deepEqual(check(c, set).fields, check({ ...c, truth: "fit", spot: null }, set).fields, c.title);
  }
});

test("칠하는 자리는 원본 글자 안이고, 숫자와 날짜를 맡은 AI는 자리를 남기지 않는다", () => {
  for (const c of [...PRACTICE, ...HIDDEN]) for (const set of [BEST, who({ remark: "rule" }), ...COMPARE.map((x) => x.set)]) for (const r of check(c, set).fields) {
    assert.ok(r.why && !/undefined|NaN|null|Infinity/.test(r.why), `${c.title} ${r.why}`);
    if (r.who === "ai" && r.field !== "remark") assert.equal(r.span, null);
    if (r.span) assert.ok(r.span[0] >= 0 && r.span[0] < r.span[1] && r.span[1] <= c.text[r.field].length, c.title);
    if (r.who === "rule" && r.field !== "remark" && !blank(c.text[r.field])) assert.ok(r.span, `${c.title} ${r.field}`);
  }
  assert.deepEqual([noEvidence(BEST), noEvidence(START).length], [[], 6]);
});

test("같은 입력이면 결과가 같고, 기준과 AI 값에 빈 글이 없다", () => {
  for (const set of [BEST, ...COMPARE.map((c) => c.set)]) assert.deepEqual(grade(set, HIDDEN), grade(set, HIDDEN));
  assert.equal(settingKey(BEST), settingKey(who({})));
  assert.notEqual(settingKey(BEST), settingKey({ ...BEST, unit: false }));
  for (const c of [...PRACTICE, ...HIDDEN]) for (const { id } of FIELDS) assert.ok(specText(c, id) && (id === "remark" || !/undefined/.test(aiText(c, id))), c.title);
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const good = grade(BEST, HIDDEN), bad = grade(START, HIDDEN);
  const a = handoff({ set: BEST, first: bad, last: good, attempts: 2, opening: { decision: "sign", opened: [1, 3], flags: [3] }, signs: { maker: "me", checker: "shift", approver: "lead" } });
  assert.match(a, /→ 통과/);
  assert.match(a, /첫 채점: 놓침 11장/);
  assert.match(a, /\(2번째\)/);
  assert.match(a, /원본 2장을 열어 봤다. 서명했고, 적합이 아닌 줄 4개 가운데 3개를 놓쳤다/);
  assert.match(a, /남는 칸: 6\/6/);
  assert.match(a, /실제 AI에게 비고를 읽혀 보고/);
  assert.doesNotMatch(a, /undefined|놓침 \d+번|이름 적기/);
  const b = handoff({ set: START, first: bad, last: bad, attempts: 1, opening: { decision: "hold", opened: [], flags: [] }, signs: { maker: "blank", checker: "ai", approver: "blank" } });
  assert.match(b, /→ 미달/);
  assert.equal(b.match(/- \[ \] ‘.*읽는 방법 고치기/g).length, 11);
  for (const t of [/비고를 누가 읽을지 정하기/, /원본 위치 남기기/, /규칙을 만든 사람과 고칠 사람의 이름 적기/, /근거를 확인할 사람 정하기/, /승인할 사람의 이름 적기/, /서명하지 않았다/, /규칙에 맡긴 칸이 없다/]) assert.match(b, t);
  const c = handoff({ set: COMPARE[3].set, first: bad, last: grade(COMPARE[3].set, HIDDEN), attempts: 2, opening: { decision: "sign", opened: [], flags: [3, 5, 6, 9] }, signs: { maker: "vendor", checker: "same", approver: "same" } });
  assert.match(c, /사람이 볼 성적서를 40장에 14장 이하로 줄이기/);
  assert.match(c, /모두 찾아 빼고 서명했다/);
  assert.equal(new Set([a, b, c]).size, 3);
});
