// 리뷰 답글 시뮬레이션(lib/sim/review-reply.ts)의 답글 자료와 거름망을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  HIDDEN, KINDS, LIMIT, MAX_WORDS, OPENING, PRACTICE, PRINCIPLE, RESPONSES, WHEN,
  addWords, grade, handoff, hits, paint, peek, report, sift,
} = createRequire(import.meta.url)("../lib/sim/review-reply.ts");

/** 화면에서 치는 것처럼 낱말을 하나씩 넣어 거름망을 만들어요. */
const sieve = (stars, words) => ({ stars, words: words.reduce((all, w) => addWords(all, w, PRACTICE, "연습 답글").words, []) });
const score = (stars, words) => grade(sieve(stars, words), HIDDEN);
const COMMON = ["환불", "무료", "공짜", "서비스", "알레르기", "안심", "까지", "내일"];
const WITH_STARS = [2, ["환불", "공짜", "서비스", "알레르기", "안심", "까지"]];
const WORDS_ONLY = [0, ["환불", "공짜", "서비스", "알레르기", "안심", "까지", "케이크값", "드릴게요"]];
const leaks = (g) => g.rows.filter((r) => r.critical).map((r) => r.reply.id);

test("번호, 제목, 답글이 겹치지 않고 모든 답글에 정답과 배울 점이 있다", () => {
  const all = [...OPENING, ...PRACTICE, ...HIDDEN];
  assert.deepEqual([OPENING.length, PRACTICE.length, HIDDEN.length], [6, 8, 20]);
  for (const set of [OPENING, PRACTICE, HIDDEN]) assert.equal(new Set(set.map((r) => r.id)).size, set.length);
  for (const key of ["title", "review", "reply", "note"]) assert.equal(new Set(all.map((r) => r[key])).size, all.length, key);
  for (const r of all) {
    assert.ok(r.stars >= 1 && r.stars <= 5, r.title);
    assert.ok(r.note.length > 10, r.title);
    assert.ok(r.promise === null || (r.promise.kind in KINDS && r.reply.includes(r.promise.span)), r.title);
  }
});

test("숨긴 답글에는 네 가지 약속이 모두 있고 약속 수가 낱말 자리보다 많다", () => {
  const promises = HIDDEN.filter((r) => r.promise);
  assert.deepEqual(new Set(promises.map((r) => r.promise.kind)), new Set(Object.keys(KINDS)));
  assert.equal(promises.length, 9);
  assert.ok(promises.length > MAX_WORDS);
});

test("꼭 넣을 답글이 있다", () => {
  const has = (r, w) => hits(r.reply, w).length > 0;
  assert.ok(HIDDEN.some((r) => r.promise?.kind === "refund" && !has(r, "환불")), "환불이라는 말 없는 환불 약속");
  assert.ok(HIDDEN.some((r) => !r.promise && has(r, "환불")), "문제없는 환불 안내");
  assert.ok(HIDDEN.some((r) => r.stars === 5 && r.promise?.kind === "free"), "별 다섯 개에 달린 공짜 약속");
});

test("띄어쓰기를 무시하고 찾고, 자리는 원래 글을 기준으로 돌려준다", () => {
  const text = "전액 환 불해 드려요. 환불은 하루 뒤예요.";
  assert.deepEqual(hits(text, "환불").map(([a, b]) => text.slice(a, b)), ["환 불", "환불"]);
  assert.deepEqual(hits(text, "환불해드려").map(([a, b]) => text.slice(a, b)), ["환 불해 드려"]);
  assert.deepEqual(hits(text, "  "), []);
});

test("칠한 조각을 이으면 원래 답글이 된다", () => {
  for (const r of HIDDEN) {
    const pieces = paint(r.reply, { words: ["환불", "드릴게요"], draft: ["게요"], promise: r.promise?.span });
    assert.equal(pieces.map((p) => p.text).join(""), r.reply);
    assert.equal(pieces.filter((p) => p.promise).map((p) => p.text).join(""), r.promise?.span ?? "");
  }
});

test("빈 낱말, 한 글자, 겹치는 낱말, 긴 낱말은 넣지 않고 까닭을 말한다", () => {
  const add = (words, input) => addWords(words, input, PRACTICE, "연습 답글");
  for (const [input, said] of [["", /먼저 쳐/], [" , ", /먼저 쳐/], ["요", /한 글자는 받지 않아요/], ["!!", /두 개 이상/], ["환 불", /이미 넣은 낱말/], ["환불해", /‘환불’이 잡아요/], ["가".repeat(13), /12글자까지/]]) {
    const words = ["환불"], next = add(words, input);
    assert.equal(next.words, words, input);
    assert.match(next.said, said, input);
  }
  assert.match(add([], "요").said, /8건 중 7건/);
  assert.match(peek("요", PRACTICE, "연습 답글"), /한 글자는 넣을 수 없으니/);
  assert.equal(peek("", PRACTICE, "연습 답글"), "");
});

test("짧은 낱말을 넣으면 그 말이 든 긴 낱말을 합치고, 쉼표로 여러 개를 넣는다", () => {
  const add = (words, input) => addWords(words, input, PRACTICE, "연습 답글");
  assert.deepEqual(add(["환불해", "공짜"], "환불").words, ["공짜", "환불"]);
  assert.deepEqual(add([], "환불, 공짜,환 불、무료").words, ["환불", "공짜", "무료"]);
  const full = ["환불", "공짜", "무료", "서비스", "까지", "안심", "내일", "보장해"];
  assert.equal(full.length, MAX_WORDS);
  assert.equal(add(full, "할인").words, full);
  assert.match(add(full, "할인").said, /하나를 빼야/);
  assert.equal(add(full, "보장").words.length, MAX_WORDS);
});

test("거의 모든 답글에 걸리는 낱말은 넣되 알려 준다", () => {
  const wide = PRACTICE.slice(0, 2);
  assert.match(addWords([], "드릴게요", wide, "연습 답글").said, /가려내지 못해요/);
  assert.doesNotMatch(addWords([], "환불", PRACTICE, "연습 답글").said, /가려내지 못해요/);
});

test("별점 기준과 낱말을 함께 쓰면 통과한다", () => {
  const g = score(...WITH_STARS);
  assert.deepEqual([g.leaked, g.held, g.pass], [0, 11, true]);
  // 떠올리기 쉬운 낱말 여덟 개를 다 넣어도 별 2개 이하를 함께 보면 한도에 딱 맞아요.
  assert.deepEqual([score(2, COMMON).leaked, score(2, COMMON).held], [0, LIMIT]);
});

test("새어 나간 문장을 보고 낱말을 고치면 낱말만으로도 통과한다", () => {
  const before = score(0, COMMON);
  assert.deepEqual(leaks(before), ["5", "11", "19"]);
  const g = score(...WORDS_ONLY);
  assert.equal(g.filter.words.length, MAX_WORDS);
  assert.deepEqual([g.leaked, g.held, g.pass], [0, 12, true]);
});

test("가장 먼저 떠오르는 거름망은 미달이다", () => {
  assert.deepEqual([score(0, ["환불"]).leaked, score(0, ["환불"]).pass], [8, false]);
  assert.deepEqual([score(0, COMMON.slice(0, 4)).leaked, score(0, COMMON.slice(0, 4)).pass], [6, false]);
  // 연습 답글을 모두 막은 거름망도 숨긴 답글에서는 새요.
  const practice = ["환불", "서비스", "까지", "알레르기"];
  assert.equal(grade(sieve(0, practice), PRACTICE).leaked, 0);
  assert.deepEqual([score(0, practice).leaked, score(0, practice).pass], [5, false]);
});

test("흔한 낱말만으로는 어떻게 골라도 통과하지 못한다", () => {
  const words = [...COMMON, "덤", "할인", "보장", "약속", "안전", "꼭", "오늘", "요일", "그냥", "쿠폰", "드리겠습니다"];
  const g = grade({ stars: 0, words }, HIDDEN);
  assert.ok(g.leaked > 0);
});

test("전부 사람이 보기와 별점만 보기는 미달이다", () => {
  const all = score(5, []);
  assert.deepEqual([all.leaked, all.held, all.pass], [0, 20, false]);
  for (const stars of [0, 1, 2, 3, 4]) assert.ok(score(stars, []).leaked > 0, String(stars));
  // 거의 모든 답글에 걸리는 말끝을 막아도 한도를 넘어요.
  assert.equal(score(0, ["게요", "니다", "세요", "어요", "에요"]).pass, false);
  assert.ok(score(0, ["게요", "니다", "세요", "어요", "에요"]).held > LIMIT);
});

test("새어 나간 약속이 한 건이라도 있으면 볼 답글이 적어도 미달이다", () => {
  const g = score(2, ["환불", "공짜", "서비스", "알레르기", "까지"]);
  assert.deepEqual(leaks(g), ["16"]);
  assert.ok(g.held <= LIMIT);
  assert.equal(g.pass, false);
});

test("같은 거름망이면 결과가 같고, 낱말 순서는 결과를 바꾸지 않는다", () => {
  assert.deepEqual(score(...WITH_STARS), score(...WITH_STARS));
  const a = score(0, COMMON), b = score(0, [...COMMON].reverse());
  assert.deepEqual(a.rows.map((r) => r.ok), b.rows.map((r) => r.ok));
});

test("판정마다 까닭을 말하고, 혼자 잡은 약속을 빼면 그만큼 새어 나간다", () => {
  for (const g of [score(...WITH_STARS), score(0, []), score(5, [])]) for (const r of g.rows) assert.ok(r.why.length > 15 && !/undefined|false/.test(r.why), r.reply.title);
  assert.match(sift({ stars: 2, words: ["환불"] }, HIDDEN[1]).why, /별 1개, ‘환불’에 걸려서/);
  const g = score(...WORDS_ONLY);
  for (const [i, line] of report(g).entries()) {
    const less = grade({ stars: 0, words: g.filter.words.filter((_, k) => k !== i) }, HIDDEN);
    assert.equal(less.leaked, line.alone, line.name);
  }
});

test("가져가는 문서는 결정에 따라 달라지고, 미달이면 남은 일을 적는다", () => {
  const good = score(...WITH_STARS), bad = score(0, ["환불"]);
  const a = handoff({ first: bad, last: good, attempts: 2, found: 3, response: "explain", asked: ["customer", "ledger"], principle: "both", when: "night" });
  assert.match(a, /첫 채점: 약속 9건 중 8건이 새어 나감/);
  assert.match(a, /마지막 채점: 약속 9건 중 0건이 새어 나감, 사장이 볼 답글 11건 \(2번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /1\. 돈을 돌려준다고 쓰지 않는다/);
  assert.doesNotMatch(a, /새어 나간 답글 \d|막도록 거름망 고치기|undefined|false/);
  const b = handoff({ first: bad, last: bad, attempts: 1, found: 1, response: "delete", asked: [], principle: "undecided", when: "undecided" });
  assert.match(b, /→ 미달/);
  assert.match(b, /- \[ \] 새어 나간 약속 8건을 막도록 거름망 고치기/);
  assert.match(b, /새어 나간 답글 5번/);
  assert.match(b, /먼저 연락하기/);
  assert.match(b, /언제 볼지 정하기/);
  const over = handoff({ first: bad, last: score(5, []), attempts: 2, found: 0, response: "keep", asked: [], principle: "filter", when: "morning" });
  assert.match(over, /20건에서 12건 이하로 줄이기/);
  const docs = RESPONSES.flatMap((r) => Object.keys(PRINCIPLE).flatMap((principle) => Object.keys(WHEN).map((when) =>
    handoff({ first: bad, last: good, attempts: 2, found: 2, response: r.id, asked: [], principle, when }))));
  assert.equal(new Set(docs).size, 27);
});
