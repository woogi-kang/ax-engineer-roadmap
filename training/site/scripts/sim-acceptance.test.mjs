// "검수 서류에 서명하기 전에" 시뮬레이션(lib/sim/acceptance.ts)의 납품본, 시험표, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  DEMO, FIELD, HIDDEN, ITEMS, MAX_ITEMS, MAX_TESTS, OPENED, PLAIN_TABLE, PRACTICE, RIGHT, TIMES, TODAY, TOLERANCES, WRONG_LIMIT,
  exportFile, grade, handoff, parse, rehearse, reopen, replay, returned, reveal, run, save, sixMonths, toForm, tried,
} = createRequire(import.meta.url)("../lib/sim/acceptance.ts");

const at = (h, m = 0) => h * 60 + m;
const line = (made, bad, start, end, then = "none") => ({ made, bad, start, end, then });
/** 한 줄로 여러 가지를 보는 풀이 */
const SHORT = [line(1000, 50, at(22), at(6, 30)), line(0, 0, at(8), at(16), "reopen"), line(300, 7, at(8), at(18), "file")];
/** 한 줄에 한두 가지만 보는 풀이 */
const LONG = [
  line(0, 0, at(8), at(16)), line(200, 10, at(8), at(16)), line(200, 6, at(22), at(6)), line(1500, 30, at(8), at(16)),
  line(500, 9, at(8), at(16, 30)), line(200, 0, at(8), at(18)), line(300, 9, at(8), at(16), "reopen"), line(300, 9, at(8), at(16), "file"),
];
const score = (g) => [g.never, g.wrong, g.pass];
const ids = (g, tone) => g.rows.filter((r) => r.tone === tone).map((r) => r.id);
const broken = HIDDEN.filter((d) => d.broken), fine = HIDDEN.filter((d) => !d.broken);
/** 화면의 입력 칸에서 만들 수 있는 시험표인지 */
const typed = (tests) => tests.length <= MAX_TESTS && tests.every((t) => {
  assert.deepEqual(parse(toForm(t)), { test: t, error: null });
  return TIMES.includes(t.start) && TIMES.includes(t.end);
});

test("요구서 여섯 줄을 손으로 계산한 값과 프로그램의 기준이 같다", () => {
  const read = (...a) => Object.values(RIGHT.read(line(...a), null));
  assert.deepEqual(read(160, 4, at(8), at(16)), ["2.5", "20.0", false]);
  assert.deepEqual(read(240, 6, at(22), at(6)), ["2.5", "30.0", false]);
  assert.deepEqual(read(170, 0, at(8), at(16, 30)), ["0.0", "20.0", false]);
  assert.deepEqual(read(1200, 60, at(8), at(16)), ["5.0", "150.0", true]);
  assert.deepEqual(read(1000, 49, at(8), at(18)), ["4.9", "100.0", false]);
  assert.deepEqual(read(0, 0, at(8), at(16)), ["0.0", "0.0", false]);
});

test("입력 칸은 요구서 밖의 값을 받지 않는다", () => {
  const form = toForm(DEMO[0]);
  for (const patch of [{ made: "" }, { bad: "" }, { made: "3", bad: "4" }, { end: form.start }, { made: "100000" }]) assert.ok(parse({ ...form, ...patch }).error, JSON.stringify(patch));
  assert.equal(parse({ ...form, made: "0", bad: "0" }).error, null);
});

test("납품본은 14개이고 번호, 제목, 배울 점이 겹치지 않으며 멀쩡한 것과 고장 난 것이 섞여 있다", () => {
  for (const key of ["id", "title", "note"]) assert.equal(new Set(HIDDEN.map((d) => d[key])).size, 14, key);
  assert.deepEqual([broken.length, fine.length], [10, 4]);
  assert.ok(HIDDEN.every((d) => d.note.length > 20));
});

test("시연 값은 고장 난 납품본까지 모두 통과한다", () => {
  for (const p of [...HIDDEN, ...PRACTICE]) assert.equal(returned(run(p.program, DEMO, "0.0")), false, p.id);
});

test("숨긴 고장은 저마다 화면에서 넣을 수 있는 값으로 드러나고, 멀쩡한 것은 드러낼 것이 없다", () => {
  for (const d of broken) {
    const lines = reveal(d.program);
    assert.ok(lines && returned(lines), d.id);
    assert.ok(typed(lines.map((l) => l.test)), d.id);
  }
  for (const d of fine) assert.equal(reveal(d.program), null, d.id);
  // 연습 납품본의 고장도 마찬가지예요.
  for (const p of PRACTICE) for (const f of p.faults) assert.ok(reveal(f), p.id);
});

test("화면에서 만들 수 있는 서로 다른 두 시험표가 통과한다", () => {
  assert.ok(typed(SHORT) && typed(LONG));
  assert.deepEqual(score(grade(SHORT, "0.5")), [0, 0, true]);
  assert.deepEqual(score(grade(LONG, "0.5")), [0, 0, true]);
  assert.equal(LONG.length, MAX_TESTS);
  // 0.1까지로 두면 정수로 보여 주는 납품본 하나를 돌려보내지만 한도 안이에요.
  assert.deepEqual([score(grade(SHORT, "0.1")), ids(grade(SHORT, "0.1"), "wrong")], [[0, 1, true], ["9"]]);
});

test("멀쩡한 납품본은 올바른 시험표를 모두 통과한다", () => {
  for (const tests of [SHORT, LONG]) for (const d of fine) assert.equal(returned(run(d.program, tests, "0.5")), false, d.id);
});

test("시연 값만 다시 넣은 시험표는 고장 난 열 개에 모두 서명한다", () => {
  for (const tol of Object.keys(TOLERANCES)) assert.deepEqual(score(grade(DEMO, tol)), [10, 0, false], tol);
});

test("평범한 값을 여덟 줄 채워도 미달이다", () => {
  assert.ok(typed(PLAIN_TABLE));
  assert.equal(PLAIN_TABLE.length, MAX_TESTS);
  const g = grade(PLAIN_TABLE, "0.5");
  assert.deepEqual(score(g), [9, 0, false]);
  assert.deepEqual(broken.filter((d) => !ids(g, "never").includes(d.id)).map((d) => d.title), ["어떤 값을 넣어도 시연 결과가 나옴"]);
});

test("허용 차이를 0으로 두면 보여 주는 방식만 다른 멀쩡한 납품본이 걸려 미달이다", () => {
  const g = grade(LONG.with(4, line(500, 7, at(8), at(16, 30))), "0.0");
  assert.equal(g.never, 0);
  assert.ok(g.wrong > WRONG_LIMIT);
  assert.equal(g.pass, false);
  for (const id of ["4", "9", "12"]) assert.ok(returned(run(HIDDEN.find((d) => d.id === id).program, [line(700, 12, at(8), at(16, 30))], "0.0")), id);
  // 요구서와 똑같이 보여 주는 납품본은 0이어도 걸리지 않아요.
  assert.equal(returned(run(RIGHT, LONG, "0.0")), false);
});

test("허용 차이를 너무 크게 두면 계산이 틀린 납품본을 놓친다", () => {
  const g = grade(LONG, "5.0");
  assert.equal(g.pass, false);
  assert.ok(g.never > 0);
});

test("빈 시험표와 아홉 줄짜리 시험표는 통과하지 못한다", () => {
  assert.deepEqual(score(grade([], "0.5")), [10, 0, false]);
  assert.equal(grade([...LONG, LONG[0]], "0.5").pass, false);
});

test("순서도 시험이다: 앞줄이 있어야 드러나는 고장이 있다", () => {
  const zero = line(200, 0, at(8), at(16)), plain = line(200, 6, at(8), at(16)), off = line(300, 9, at(8), at(16), "reopen");
  const caught = (id, ...tests) => returned(run(HIDDEN.find((d) => d.id === id).program, tests, "0.5"));
  assert.deepEqual([caught("10", zero, plain), caught("10", plain, zero)], [false, true]);
  assert.deepEqual([caught("14", off, plain), caught("14", plain, off)], [false, true]);
});

test("채점하는 함수와 눌러 보는 화면이 같은 결과를 낸다", () => {
  for (const d of [...HIDDEN, ...PRACTICE]) {
    let s = OPENED;
    run(d.program, LONG, "0.5").forEach((l, i) => {
      s = save(d.program, s, l.test);
      assert.deepEqual(s.shown, l.got, `${d.id} ${i}`);
      if (l.test.then === "reopen") s = reopen(d.program, s);
      if (l.test.then === "file") assert.equal(exportFile(d.program, s).file.length - 1, l.kept.got, d.id);
      assert.deepEqual(replay(d.program, LONG.slice(0, i + 1)), s, `${d.id} ${i}`);
    });
  }
  const empty = HIDDEN.find((d) => d.id === "6").program;
  assert.equal(save(empty, OPENED, LONG[0]).blank, true);
});

test("같은 입력이면 결과가 같고, 채점이 시험표를 바꾸지 않는다", () => {
  const before = structuredClone(LONG);
  assert.deepEqual(score(grade(LONG, "0.5")), score(grade(LONG, "0.5")));
  assert.deepEqual(grade(LONG, "0.5").rows.map((r) => [r.tone, r.why]), grade(LONG, "0.5").rows.map((r) => [r.tone, r.why]));
  assert.deepEqual(LONG, before);
});

test("첫 화면: 오늘 납품된 프로그램은 야간 작업과 껐다 켜기에서 어긋난다", () => {
  const lines = run(TODAY, FIELD, "0.5");
  assert.deepEqual(lines.map((l) => l.misses), [[], ["시간당 생산량"], ["껐다 켠 뒤 일보"]]);
  assert.equal(lines[1].got.speed, "-15.0");
  assert.deepEqual(lines[2].kept, { want: 3, got: 0 });
  assert.deepEqual(tried([...DEMO, FIELD[0], FIELD[1]]), { own: 2, odd: 1 });
  assert.deepEqual(tried(DEMO), { own: 0, odd: 0 });
});

test("연습 납품본: 찾은 고장 수만 알려 주고, 멀쩡한 것은 허용 차이 0에서 걸린다", () => {
  const [today, digits, count] = PRACTICE;
  assert.deepEqual([rehearse(today, DEMO, "0.0").found, rehearse(today, SHORT, "0.5").found], [0, 2]);
  assert.deepEqual([rehearse(digits, SHORT, "0.0").back, rehearse(digits, SHORT, "0.5").back], [true, false]);
  assert.deepEqual([rehearse(count, DEMO, "0.5").found, rehearse(count, [line(1000, 9, at(8), at(16))], "0.5").found], [0, 1]);
});

test("받아 둔 두 가지에 따라 여섯 달 동안 고칠 수 있는 일이 달라진다", () => {
  const g = grade(LONG, "0.5");
  const after = (...items) => sixMonths(items, g).map((e) => e.after).join(" ");
  assert.equal(after("source", "guide"), "paid paid fixed stuck");
  assert.equal(after("admin", "data"), "fixed stuck stuck fixed");
  assert.equal(after(), "stuck stuck stuck stuck");
  const pairs = ITEMS.flatMap((a, i) => ITEMS.slice(i + 1).map((b) => after(a.id, b.id)));
  assert.equal(MAX_ITEMS, 2);
  assert.equal(new Set(pairs).size, 6);
  // 채점에서 놓친 고장이 있으면 넉 달 뒤의 일로 나와요.
  const missed = sixMonths(["source", "guide"], grade(DEMO, "0.0"))[1].what;
  assert.ok(missed.includes(HIDDEN.find((d) => d.broken).title));
});

test("결정이 다르면 문서도 다르고, 미달이면 남은 일에 놓친 고장이 적힌다", () => {
  const good = grade(SHORT, "0.5"), bad = grade(DEMO, "0.0");
  const base = { sign: "hold", tests: SHORT, tol: "0.5", first: bad, last: good, attempts: 2, items: ["source", "guide"] };
  const docs = [base, { ...base, sign: "sign" }, { ...base, items: ["admin", "data"] }, { ...base, tol: "0.1" }, { ...base, tests: LONG }, { ...base, tests: DEMO, tol: "0.0", last: bad, attempts: 1 }].map(handoff);
  assert.equal(new Set(docs).size, docs.length);
  const left = (doc) => doc.split("## 남은 일")[1].split("## 처음 판단")[0];
  for (const d of broken) {
    assert.ok(left(docs.at(-1)).includes(d.title), d.id);
    assert.ok(!left(docs[0]).includes(d.title), d.id);
  }
  assert.ok(left(docs[0]).includes("관리자 비밀번호") && !left(docs[0]).includes("‘소스’"));
  assert.match(docs[0], /결과는 통과/);
  assert.match(docs.at(-1), /결과는 미달/);
  for (const doc of docs) assert.doesNotMatch(doc, /undefined|NaN|false/);
});
