// "주문 마흔 건이 서른일곱 건이 됐어요" 시뮬레이션(lib/sim/order-count.ts)의 읽는 규칙, 채점, 문서를 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  BUNDLE, CALL_LIMIT, CHECK, FIELDS, HIDDEN, OPENING, PRACTICE, START, SWITCHES, WRONG_LIMIT,
  byHour, checksOf, closing, effect, fate, grade, handoff, ordersOf, pieces, promptLines, review, samePrompt, tooLate, transcribe, trouble, visits,
} = createRequire(import.meta.url)("../lib/sim/order-count.ts");

/** 화면의 체크 상자와 고르기만으로 만들 수 있는 풀이 */
const BEST = { careful: false, numbers: true, blank: true, thread: true, people: true, bundle: "near", confirm: ["item", "qty", "time"], check: "numbers" };
const ALL_CONFIRM = { ...BEST, confirm: Object.keys(FIELDS) };
const talks = { OPENING, PRACTICE, HIDDEN };
const prompts = { START, CAREFUL: { ...START, careful: true }, BEST, ALL_CONFIRM, COUNT: { ...BEST, check: "count" } };
const score = (p) => { const g = grade(HIDDEN, p); return [g.lost, g.wrong, g.calls, g.pass]; };
const say = (...texts) => texts.map(([at, who, text], i) => ({ n: i + 1, at, who, text }));
const one = (text, p = START) => transcribe(say([600, "손님", text]), p);

test("숨긴 하루는 주문 40건이고, 처음 지시로 옮기면 표가 37줄이 된다", () => {
  assert.equal(HIDDEN.truths.length, 40);
  const g = grade(HIDDEN, START);
  assert.equal(g.orders, 37);
  // 세 줄이 모자라 보여도 사라진 주문은 더 많아요. 없던 주문이 자리를 채워서예요.
  assert.ok(g.lost > 3 && g.ghosts.length > 0);
});

test("첫 화면에서 사라진 주문은 두 건이고, 표만 봐서는 알 수 없다", () => {
  const g = grade(OPENING, START);
  assert.deepEqual(g.marks.filter((m) => m.tone === "never").map((m) => m.truth.who), ["지우네", "조약국", "백선생"]);
  const names = ordersOf(g.sheet).map((r) => r.who);
  assert.ok(!names.includes("지우네") && !names.includes("조약국") && !names.includes("백선생"));
  assert.equal(closing(g.sheet, START), `모두 ${names.length}건을 정리했어요.`);
  const r = review(OPENING, g, [4, 7, 8]);
  assert.deepEqual([r.hit.map((m) => m.truth.who), r.missed.map((m) => m.truth.who), r.other.map((o) => o.m.n)], [["지우네"], ["조약국", "백선생"], [7, 8]]);
});

test("번호와 제목, 배울 점이 겹치지 않고 모든 주문에 정답이 있다", () => {
  for (const [name, { messages, truths }] of Object.entries(talks)) {
    for (const key of ["id", "title"]) assert.equal(new Set(truths.map((t) => t[key])).size, truths.length, `${name} ${key}`);
    messages.forEach((m, i) => assert.ok(m.n === i + 1 && (!i || messages[i - 1].at <= m.at), `${name} ${m.n}`));
    for (const t of truths) {
      assert.ok(t.from.length && t.note && t.items.length && t.items.every((i) => i.qty > 0) && t.time >= 600 && t.time < 1140, `${name} ${t.title}`);
      assert.ok(t.from.every((n) => messages[n - 1]), t.title);
    }
  }
  assert.equal(new Set(HIDDEN.truths.map((t) => t.note)).size, 40);
});

test("정답을 지우거나 바꿔도 표는 똑같이 만들어진다", () => {
  for (const { messages, truths } of Object.values(talks)) {
    const bare = messages.map(({ n, at, who, text }) => ({ n, at, who, text }));
    for (const p of Object.values(prompts)) {
      const before = transcribe(messages, p);
      assert.deepEqual(transcribe(bare, p), before);
      const wrong = truths.map((t) => ({ ...t, items: [{ name: "없는 물건", qty: 99 }], time: 0 }));
      assert.deepEqual(grade({ messages, truths: wrong }, p).sheet, before);
      assert.deepEqual(grade({ messages, truths: [] }, p).sheet, before);
    }
  }
});

test("글자를 바꾸면 표도 바뀐다", () => {
  const row = (text, p) => ordersOf(one(text, p))[0];
  assert.deepEqual(row("티라미수 두 개 3시요").items, [{ name: "티라미수", qty: 2 }]);
  assert.deepEqual(row("티라미수 열두 개 3시요").items, [{ name: "티라미수", qty: 12 }]);
  assert.deepEqual(row("스콘 4개랑 쿠키 6개 11시 반요"), { ...row("스콘 4개랑 쿠키 6개 11시 반요"), time: 690, items: [{ name: "스콘", qty: 4 }, { name: "쿠키", qty: 6 }] });
  assert.equal(row("쿠키 열 개 내일 오전 10시 반에요").time, 630);
  assert.equal(row("쿠키 하나 5시요").items[0].qty, 1);
  assert.deepEqual([row("쿠키 하나 내일 말고 모레 5시요").day, row("쿠키 4개 말고 6개로 5시요").items[0].qty], ["모레", 6]);
  // 초의 개수를 케이크 수량으로 읽지 않아요.
  assert.deepEqual(row("초코케이크 하나 5시 초 세 개요").items, [{ name: "초코케이크", qty: 1 }]);
  assert.equal(pieces("쿠키 두 개 3시요").map((p) => p.text).join(""), "쿠키 두 개 3시요");
});

test("켜는 줄마다 하는 일이 다르다", () => {
  const blank = { ...START, blank: true };
  assert.deepEqual([one("쿠키 주세요").rows[0].items[0].qty, one("쿠키 주세요", blank).rows[0].items[0].qty], [1, null]);
  assert.deepEqual(one("쿠키 주세요").rows[0].made, ["qty", "time"]);
  assert.equal(one("지난번이랑 똑같이요").rows.length, 0);
  assert.equal(one("지난번이랑 똑같이요", { ...START, confirm: ["item"] }).rows[0].kind, "check");
  assert.equal(one("쿠키 열 개면 얼마예요?").rows.length, 0);
  assert.equal(one("쿠키 열 개면 얼마예요?", { ...START, careful: true }).rows.length, 1);
  assert.equal(one("저는 쿠키 두 개 1시요 언니는 스콘 하나 3시요", { ...START, people: true }).rows.length, 2);
  const pieces3 = say([600, "가", "쿠키요"], [601, "나", "스콘 하나 2시요"], [602, "가", "두 개"], [605, "가", "4시요"]);
  assert.equal(fate(transcribe(pieces3, { ...START, bundle: "near" }), 1), "쿠키 2개 · 오늘 · 16:00");
  const late = say([600, "가", "쿠키 두 개 4시요"], [700, "가", "취소할게요"]);
  assert.equal(transcribe(late, START).rows[0].kind, "order");
  assert.equal(transcribe(late, { ...START, thread: true }).rows[0].kind, "cancel");
  // 한 사람 말을 모두 묶으면 따로 낸 주문까지 섞여요.
  const twice = say([600, "가", "쿠키 두 개 4시요"], [800, "가", "스콘 하나 내일 1시요"]);
  assert.deepEqual(["near", "all"].map((bundle) => transcribe(twice, { ...START, bundle }).rows.length), [2, 1]);
});

test("지시를 모두 고친 풀이는 연습과 채점을 통과한다", () => {
  assert.ok(grade(PRACTICE, BEST).pass);
  assert.deepEqual(score(BEST), [0, 0, 11, true]);
  // 화면에서 고를 수 있는 값만 썼는지 확인해요.
  assert.ok(BEST.bundle in BUNDLE && BEST.check in CHECK && BEST.confirm.every((f) => f in FIELDS));
  assert.deepEqual(Object.keys(BEST).sort(), [...SWITCHES.map((s) => s.id), "bundle", "confirm", "check"].sort());
});

test("먼저 떠오르는 지시는 모두 미달이다", () => {
  assert.equal(score(START).at(-1), false);
  const careful = grade(HIDDEN, prompts.CAREFUL);
  assert.ok(careful.orders > 37 && careful.lost > 0 && !careful.pass);
  // 줄 수가 꼭 40이 되어도 사라진 주문은 남아요.
  const forty = grade(HIDDEN, { ...START, careful: true, bundle: "near" });
  assert.deepEqual([forty.orders, forty.lost > 0, forty.pass], [40, true, false]);
});

test("모든 칸을 확인 필요로 보내면 사라진 주문은 없어도 전화가 너무 많아 미달이다", () => {
  const g = grade(HIDDEN, ALL_CONFIRM);
  assert.deepEqual([g.lost, g.wrong, g.pass], [0, 0, false]);
  assert.ok(g.calls > CALL_LIMIT * 3);
  for (const f of ["day", "pack", "note"]) assert.ok(grade(HIDDEN, { ...BEST, confirm: [...BEST.confirm, f] }).calls > CALL_LIMIT, f);
});

test("AI가 센 건수를 믿으면 사라진 주문을 모르고, 대화 번호로 맞추면 드러난다", () => {
  const count = grade(HIDDEN, prompts.COUNT), numbers = grade(HIDDEN, BEST);
  assert.deepEqual([count.lost > 0, count.pass, numbers.lost, numbers.pass], [true, false, 0, true]);
  // AI가 센 값은 언제나 자기가 만든 줄 수와 같아요.
  assert.match(closing(count.sheet, prompts.COUNT), new RegExp(`모두 ${count.sheet.rows.filter((r) => r.kind !== "cancel").length}건이고 빠진 주문은 없어요`));
  // 어떤 지시를 켜도 번호를 맞추지 않으면 사라지는 주문이 남아요.
  for (const careful of [false, true]) for (const bundle of Object.keys(BUNDLE)) for (const check of ["none", "count"]) {
    assert.ok(grade(HIDDEN, { ...BEST, careful, bundle, check }).lost > 0);
  }
  // 줄에 번호가 없으면 맞출 것도 없어요.
  assert.ok(grade(HIDDEN, { ...BEST, numbers: false }).lost > 0);
});

test("풀이에서 한 줄만 빼도 미달이 되는 줄과, 빼도 되는 칸이 있다", () => {
  for (const id of ["numbers", "blank", "thread", "people"]) assert.equal(grade(HIDDEN, { ...BEST, [id]: false }).pass, false, id);
  assert.equal(grade(HIDDEN, { ...BEST, bundle: "off" }).pass, false);
  const passing = [BEST, { ...BEST, bundle: "all" }, { ...BEST, confirm: ["qty", "time"] }, { ...BEST, confirm: ["item", "time"] }, { ...BEST, careful: true }];
  for (const p of passing) assert.ok(grade(HIDDEN, p).pass, JSON.stringify(p));
});

test("한도는 넘기 전까지만 통과다", () => {
  const all = grade(HIDDEN, { ...BEST, bundle: "all" });
  assert.equal(all.wrong, WRONG_LIMIT);
  assert.equal(all.pass, true);
  assert.equal(grade(HIDDEN, { ...BEST, careful: true }).calls, CALL_LIMIT);
});

test("같은 입력이면 결과가 같고, 자료를 고치지 않는다", () => {
  for (const t of Object.values(talks)) for (const p of Object.values(prompts)) {
    const copy = structuredClone(t);
    assert.deepEqual(grade(t, p), grade(t, p));
    assert.deepEqual(t, copy);
  }
});

test("어느 말이든 표, 확인 필요, 취소, 남은 번호 가운데 한 곳에는 있다", () => {
  for (const { messages } of Object.values(talks)) for (const p of Object.values(prompts)) {
    const s = transcribe(messages, p), used = new Set(s.rows.flatMap((r) => r.from));
    for (const m of messages) assert.notEqual(used.has(m.n), s.unused.includes(m.n), `${m.n}`);
    for (const r of ordersOf(s)) if (!p.blank) assert.ok(r.time !== null && r.items.every((i) => i.qty !== null));
    if (!p.confirm.length) assert.equal(checksOf(s).length, 0);
  }
});

test("한 줄을 바꾸면 달라진 말만 알려 준다", () => {
  const on = effect(PRACTICE.messages, START, { ...START, blank: true }, "blank");
  assert.ok(on.changes.length > 0 && on.changes.every((c) => c.before !== c.after));
  assert.equal(effect(PRACTICE.messages, START, { ...START, numbers: true }, "numbers").changes.length, 0);
  assert.match(effect(PRACTICE.messages, START, { ...START, confirm: ["qty"] }, "confirm").say, /비는 칸이 없어요/);
  assert.match(effect(PRACTICE.messages, START, { ...START, check: "numbers" }, "check").say, /번호가 없어서/);
  for (const s of SWITCHES) if (s.id !== "numbers") assert.ok(effect(PRACTICE.messages, START, { ...START, [s.id]: true }, s.id).changes.length > 0, s.id);
  assert.ok(samePrompt({ ...START, confirm: ["qty", "item"] }, { ...START, confirm: ["item", "qty"] }));
});

test("읽을 설명에 빈 값이 섞이지 않는다", () => {
  for (const t of Object.values(talks)) for (const p of Object.values(prompts)) {
    const g = grade(t, p);
    for (const m of g.marks) {
      assert.doesNotMatch(m.why + m.scene, /undefined|NaN|null/);
      assert.equal(m.tone === "ok", m.scene === "", m.truth.title);
    }
    for (const v of visits(g)) assert.doesNotMatch(v.text, /undefined|NaN|null/);
    for (const m of t.messages) assert.doesNotMatch(fate(g.sheet, m.n), /undefined|NaN|null/);
    assert.equal(byHour(g).flatMap((h) => h.tones).length, t.truths.length);
    assert.equal(new Set(visits(g).map((v) => v.key)).size, visits(g).length);
  }
  assert.equal(trouble(grade(HIDDEN, BEST)).length, 0);
  assert.ok(trouble(grade(HIDDEN, ALL_CONFIRM)).length > 0);
});

test("번호를 늦게 맞출수록 손님이 온 뒤에야 확인하는 주문이 는다", () => {
  const g = grade(HIDDEN, BEST);
  assert.deepEqual(["now", "twice", "close"].map((w) => tooLate(HIDDEN, g, w)), [0, 3, 6]);
});

test("가져가는 문서는 결정에 따라 다르고, 미달이면 남은 일이 적힌다", () => {
  const first = grade(HIDDEN, START), good = grade(HIDDEN, BEST), count = grade(HIDDEN, prompts.COUNT);
  const a = handoff({ prompt: BEST, first, last: good, attempts: 2, found: 2, when: "twice", form: "form" });
  assert.match(a, /→ 통과/);
  assert.match(a, /첫 채점: 사라진 주문 8건/);
  assert.match(a, /3건 가운데 2건을 찾았다/);
  assert.doesNotMatch(a, /사라짐|0건이 되도록|undefined|false/);
  for (const line of promptLines(BEST)) assert.ok(a.includes(line), line);
  const b = handoff({ prompt: START, first, last: first, attempts: 1, found: 0, when: "undecided", form: "undecided" });
  assert.match(b, /→ 미달/);
  assert.match(b, /- \[ \] 말없이 사라진 주문이 0건이 되도록 지시 고치기/);
  assert.match(b, /- \[ \] AI가 빈칸을 지어내지 않게 하기/);
  assert.match(b, /- \[ \] 번호를 언제 맞출지 정하기/);
  assert.equal(b.match(/^- 사라짐 /gm).length, first.lost);
  const c = handoff({ prompt: prompts.COUNT, first, last: count, attempts: 3, found: 1, when: "close", form: "ask" });
  assert.match(c, /빠진 주문이 없다는 근거로 쓰지 않는다/);
  assert.equal(new Set([a, b, c]).size, 3);
  // 문서만 ‘한다’체예요.
  assert.doesNotMatch(a.split("\n").filter((l) => !/^\d+\. /.test(l)).join("\n"), /[가-힣](?:어요|아요|해요|예요|에요)/);
});
