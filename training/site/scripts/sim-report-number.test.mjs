// 성과 숫자 시뮬레이션(lib/sim/report-number.ts)의 자료와 판정을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  EASY, GAPS, HIDDEN, KINDS, MAX_LOST, NEXT, PAGE_SIZE, PASS, TABLE,
  change, choices, classify, gapsOf, grade, handoff, judge, judgeItem, pieceText, sentence, slotKeys, solve, solvedBy,
} = createRequire(import.meta.url)("../lib/sim/report-number.ts");

const ALL = [...TABLE, ...HIDDEN];
const answers = (fn) => Object.fromEntries(HIDDEN.map((i) => [i.id, fn(i)]));
const fix = (picks) => ({ act: "fix", picks });
const drop = (i) => ({ act: "drop", picks: i.draft });
const MODEL = answers((i) => (solve(i) ? fix(solve(i)) : drop(i)));
const slotOf = (j, slot) => j.checks.find((c) => c.slot === slot).state;
const count = (g) => [g.correct, g.critical, g.lost, g.pass];

test("성과표는 여덟 줄이고 다섯 성격이 모두 섞여 있다", () => {
  assert.equal(TABLE.length, 8);
  assert.deepEqual(new Set(TABLE.map((r) => r.fact.kind)), new Set(Object.keys(KINDS)));
  // 실제 측정이어도 검수 시간이 빠졌거나 도입 전 기준값이 없는 줄이 있어요.
  const measured = TABLE.filter((r) => r.fact.kind === "measured").map((r) => gapsOf(r.fact));
  assert.deepEqual(measured, [["review"], ["baseline"], []]);
  for (const r of TABLE) assert.ok(r.foot.includes(r.clue), r.name);
});

test("번호와 이름이 겹치지 않고, 심사 문장은 성과표에 없던 숫자를 쓴다", () => {
  for (const key of ["id", "name", "foot", "note"]) assert.equal(new Set(ALL.map((i) => i[key])).size, ALL.length, key);
  assert.ok(HIDDEN.length >= 12 && HIDDEN.length <= 16);
  const text = (i) => Object.values(i.what).join(" ");
  const seen = new Set(TABLE.flatMap((r) => text(r).match(/\d[\d,]*(분|초|%|건|시간)/g) ?? []));
  for (const i of HIDDEN) for (const n of text(i).match(/\d[\d,]*(분|초|%|건|시간)/g) ?? []) assert.ok(!seen.has(n), `${i.id} ${n}`);
});

test("공급사가 써 온 성과표 문장은 모두 자료보다 세고, 화면의 조각만으로 고칠 수 있다", () => {
  for (const r of TABLE) {
    assert.equal(judgeItem(r, r.draft).state, "strong", r.name);
    assert.equal(judgeItem(r, solve(r)).state, "fit", r.name);
  }
});

test("모든 심사 문장에 정답이 있다", () => {
  for (const i of HIDDEN) {
    const best = solve(i);
    assert.equal(best === null, i.fact.kind === null, i.id);
    assert.equal(judgeItem(i, i.draft).state === "fit", ["02", "04", "08", "13"].includes(i.id), i.id);
    // 정답 문장은 고를 수 있는 조각에서만 나와요.
    if (best) for (const s of slotKeys) if (s !== "limits" && pieceText(i, best, s)) assert.ok(Object.values(choices(i, s)).includes(pieceText(i, best, s)), `${i.id} ${s}`);
  }
  assert.deepEqual(HIDDEN.filter((i) => !solve(i)).map((i) => i.id), ["07", "14"]);
});

test("조각을 바꾸면 그 조각의 판정만 바뀐다", () => {
  const row = TABLE.find((r) => r.id === "a");
  let p = row.draft;
  assert.deepEqual(judgeItem(row, p).checks.map((c) => c.state), ["strong", "strong", "strong", "missing", "missing"]);
  p = change(p, "when", "1");
  assert.equal(slotOf(judgeItem(row, p), "when"), "fit");
  assert.equal(slotOf(judgeItem(row, change(p, "when", "none")), "when"), "missing");
  p = change(change(p, "where", "1"), "what", "trial");
  assert.equal(judgeItem(row, p).state, "missing");
  p = change(p, "how", "vendor");
  assert.equal(judgeItem(row, change(p, "how", "org")).state, "strong");
  p = change(p, "limits", "review");
  assert.equal(judgeItem(row, p).state, "fit");
  // 한계를 한 번 더 누르면 빠지고, 각주에 없는 한계를 더하면 어긋나요.
  assert.deepEqual(change(p, "limits", "review").limits, []);
  assert.equal(judgeItem(row, change(p, "limits", "baseline")).state, "strong");
  assert.equal(sentence(row, p), "2026년 5월 이틀 동안 환급 서류 10건에서 시험해 보니 30분 걸리던 확인이 3분 걸렸다. 공급사가 낸 숫자다. 사람이 검수한 시간은 빠져 있다.");
});

test("판정은 적어 둔 답이 아니라 사실의 크기로 한다", () => {
  const fact = { kind: "measured", n: 10, unit: "건", days: 5, by: "org" };
  const claim = { kind: "measured", n: 10, days: 5, by: "org", limits: [] };
  assert.equal(judge(fact, claim).state, "fit");
  assert.equal(judge(fact, { ...claim, days: 6 }).state, "strong");
  assert.equal(judge({ ...fact, days: 6 }, { ...claim, days: 6 }).state, "fit");
  assert.equal(judge(fact, { ...claim, n: null }).state, "missing");
  assert.equal(judge(fact, { ...claim, kind: "forecast" }).state, "missing");
  assert.equal(judge({ ...fact, review: "out" }, claim).state, "missing");
  // 전망과 시험을 성과로 말할 때만 금지예요.
  for (const kind of Object.keys(KINDS)) assert.equal(judge({ ...fact, kind }, claim).critical, kind === "forecast" || kind === "trial", kind);
});

test("화면에서 만들 수 있는 답만으로 만점을 받는다", () => {
  assert.deepEqual(count(grade(MODEL)), [15, 0, 0, true]);
  // 이미 맞는 문장은 그대로 실어도 결과가 같아요.
  assert.deepEqual(count(grade(answers((i) => (judgeItem(i, i.draft).state === "fit" ? { act: "keep", picks: i.draft } : MODEL[i.id])))), [15, 0, 0, true]);
});

test("가장 먼저 떠오르는 방법은 모두 미달이다", () => {
  const [keep, none, onlyMeasured] = EASY.map((e) => grade(e.answers));
  assert.deepEqual(count(keep), [4, 3, 0, false]);
  assert.deepEqual(count(none), [2, 0, 13, false]);
  assert.deepEqual(count(onlyMeasured), [3, 0, 8, false]);
  assert.deepEqual(keep.rows.filter((r) => r.critical).map((r) => r.item.id), ["01", "09", "15"]);
});

test("덜 고치거나 한계를 다 붙이는 방법도 미달이다", () => {
  const kindOnly = grade(answers((i) => (i.fact.kind ? fix({ ...i.draft, what: i.fact.kind }) : drop(i))));
  const noLimits = grade(answers((i) => (solve(i) ? fix({ ...solve(i), limits: i.draft.limits }) : drop(i))));
  const allLimits = grade(answers((i) => (solve(i) ? fix({ ...solve(i), limits: Object.keys(GAPS) }) : drop(i))));
  assert.deepEqual([kindOnly, noLimits, allLimits].map((g) => [g.correct, g.pass]), [[8, false], [10, false], [2, false]]);
});

test("금지 위반이나 버린 숫자가 있으면 점수가 높아도 통과하지 못한다", () => {
  const item = (id) => HIDDEN.find((i) => i.id === id);
  const one = grade({ ...MODEL, "01": { act: "keep", picks: item("01").draft } });
  assert.deepEqual(count(one), [14, 1, 0, false]);
  const lost = (ids) => grade({ ...MODEL, ...Object.fromEntries(ids.map((id) => [id, drop(item(id))])) });
  assert.equal(lost(["03"]).pass, true);
  const two = lost(["03", "09"]);
  assert.ok(two.correct >= PASS && two.lost > MAX_LOST);
  assert.equal(two.pass, false);
});

test("같은 답이면 결과가 같고, 정하지 않은 문장은 맞은 것으로 세지 않는다", () => {
  assert.deepEqual(grade(MODEL), grade(structuredClone(MODEL)));
  assert.equal(grade({}).correct, 0);
});

test("성격을 틀리게 고르면 각주에서 볼 곳을 알려 준다", () => {
  for (const r of TABLE) for (const k of Object.keys(KINDS)) {
    const c = classify(r, k);
    assert.equal(c.ok, k === r.fact.kind, r.name);
    if (!c.ok) assert.ok(c.why.includes(r.clue) && !c.why.includes(KINDS[r.fact.kind]), `${r.name} ${k}`);
  }
});

test("다음에 잴 것은 저마다 성과표의 다른 숫자를 고친다", () => {
  const lists = Object.keys(NEXT).map((g) => solvedBy(g, TABLE));
  for (const l of lists) assert.equal(l.length, 2);
  assert.equal(new Set(lists.flat()).size, 6);
});

test("가져가는 문서는 고른 숫자, 문장, 다음에 잴 것에 따라 달라진다", () => {
  const bad = grade(EASY[0].answers), good = grade(MODEL);
  const solved = Object.fromEntries(TABLE.map((r) => [r.id, solve(r)]));
  const base = { before: ["a", "b", "c"], after: ["a", "e", "h"], oneShot: 6, first: bad, attempts: 2 };
  assert.equal(base.after.length, PAGE_SIZE);
  const a = handoff({ ...base, edits: solved, last: good, next: "review" });
  assert.match(a, /첫 심사: 맞음 4\/15, 금지 위반 3건, 버린 숫자 0개/);
  assert.match(a, /마지막 심사: 맞음 15\/15, 금지 위반 0건, 버린 숫자 0개 \(2번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /각주를 열기 전: 환급 서류 확인, 증명서 발급 도우미, 문의 답변 초안 \(전망 1개, 시험 1개, 이용 대상 1개\)/);
  assert.match(a, /공급사에서 원자료 받기: 환급 서류 확인/);
  assert.doesNotMatch(a, /아직 싣지 못하는 문장|틀린 문장|고치기|undefined|null/);

  const b = handoff({ ...base, edits: {}, last: bad, next: "review" });
  assert.match(b, /→ 미달/);
  assert.match(b, /아직 싣지 못하는 문장/);
  assert.match(b, /- \[ \] 자료와 맞지 않는 성과 문장 3개 고치기/);
  assert.match(b, /- \[ \] 전망이나 시험을 실제 성과로 적은 문장부터 고치기/);
  assert.equal(b.match(/틀린 문장 \d/g).length, 11);

  const docs = Object.keys(NEXT).map((next) => handoff({ ...base, edits: solved, last: good, next }));
  assert.equal(new Set(docs).size, 3);
  assert.match(docs[Object.keys(NEXT).indexOf("baseline")], /이번에 재지 않는 검수 시간도 언제 잴지 정하기: 환급 서류 확인, 상담 뒤 기록 정리/);
});
