// 계기판 사진 시뮬레이션(lib/sim/gauge.ts)의 사진, 판독기, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  COMPARE, DANGER, HIDDEN, LIMIT, PLAY, PRACTICE, SIZE, START, TOLERANCE,
  advice, check, describe, drawGauge, fooled, grade, handoff, judge, look, personLimit, playShot, readGauge, ro, route, ruleLines, yo,
} = createRequire(import.meta.url)("../lib/sim/gauge.ts");

const ALL = [...PRACTICE, ...HIDDEN];
const MODEL = { cut: 50, nearOn: true, near: 5, jumpOn: true, jump: 15 };
const read = (p) => look(p).reading;
const byId = (g, id) => g.rows.find((r) => r.photo.id === id);
const score = (g) => [g.never, g.wrong, g.person, g.pass];

test("연습 30장과 숨긴 40장이 있고, 번호와 제목이 겹치지 않고, 정답과 배울 점이 있다", () => {
  assert.deepEqual([PRACTICE.length, HIDDEN.length], [30, 40]);
  for (const set of [PRACTICE, HIDDEN]) assert.equal(new Set(set.map((p) => p.id)).size, set.length);
  assert.equal(new Set(ALL.map((p) => p.title)).size, 70);
  assert.equal(new Set(ALL.map((p) => p.shot.seed)).size, 70);
  for (const { title, shot, prev, note } of ALL) {
    assert.ok(shot.value >= 0 && shot.value <= 100 && prev >= 0 && prev <= 100, title);
    assert.ok(note.length > 8, title);
    assert.ok(describe(shot).length > 3, title);
  }
});

test("사진은 180×180 회색조 배열이고 같은 설정이면 픽셀까지 같다", () => {
  for (const p of [PRACTICE[2], HIDDEN[18]]) {
    const a = drawGauge(p.shot), b = drawGauge(p.shot);
    assert.ok(a instanceof Uint8ClampedArray);
    assert.equal(a.length, SIZE * SIZE);
    assert.deepEqual(a, b);
    assert.notDeepEqual(a, drawGauge({ ...p.shot, seed: p.shot.seed + 1 }));
    assert.deepEqual(readGauge(a), readGauge(b));
  }
});

test("판독기는 픽셀만 받고, 깨끗한 사진은 0부터 100까지 한 눈금 안으로 읽는다", () => {
  assert.equal(readGauge.length, 1);
  for (let value = 0; value <= 100; value += 1) {
    const r = readGauge(drawGauge({ value, seed: value }));
    assert.ok(Math.abs(r.value - value) <= 1, `${value} → ${r.value}`);
    assert.ok(r.sure >= 90, `${value}: ${r.sure}`);
  }
});

test("판독 결과는 픽셀을 바꾸면 따라 바뀐다", () => {
  const flat = readGauge(new Uint8ClampedArray(SIZE * SIZE).fill(200));
  assert.equal(flat.sure, 0);
  // 좌우를 뒤집은 사진에서는 바늘도 반대쪽에 있어요.
  const px = drawGauge({ value: 30, seed: 1 }), flip = px.map((_, i) => px[Math.floor(i / SIZE) * SIZE + (SIZE - 1 - (i % SIZE))]);
  assert.ok(Math.abs(readGauge(flip).value - 70) <= 1);
});

test("자신 있게 틀리는 사진이 연습과 숨긴 묶음에 모두 있다", () => {
  for (const set of [PRACTICE, HIDDEN]) {
    const sureWrong = set.filter((p) => fooled(read(p), p.shot.value));
    const far = sureWrong.filter((p) => Math.abs(read(p).value - p.shot.value) > TOLERANCE);
    assert.ok(far.length >= 3, `${far.length}`);
    // 비친 줄과 긁힌 자국 두 가지 까닭이 모두 있고, 판독기는 바로 그 줄을 바늘로 봤어요.
    for (const kind of ["streak", "scratch"]) {
      assert.ok(far.some((p) => p.shot[kind] && Math.abs(read(p).value - p.shot[kind][0]) <= 2), kind);
    }
    // 위험을 정상으로 읽은 사진보다 자신 없게, 하지만 맞게 읽은 사진이 여럿 있어요.
    const top = Math.max(...far.filter((p) => p.shot.value >= DANGER).map((p) => read(p).sure));
    assert.ok(set.filter((p) => read(p).sure < top && check(read(p).value, p.shot.value) === "ok").length >= 10);
  }
});

test("경계에서 조금 낮게 읽은 사진과, 직전 값 근처로 틀린 사진이 두 묶음에 모두 있다", () => {
  for (const set of [PRACTICE, HIDDEN]) {
    const never = set.filter((p) => check(read(p).value, p.shot.value) === "never");
    assert.ok(never.some((p) => read(p).sure >= 90 && p.shot.value - read(p).value <= TOLERANCE), "경계");
    assert.ok(never.some((p) => read(p).sure < 50 && Math.abs(read(p).value - p.prev) <= 5 && read(p).value < 70), "직전 값 근처");
  }
});

test("화면에서 만들 수 있는 설정에 통과하는 풀이가 있고, 연습에서도 위험을 놓치지 않는다", () => {
  const g = grade(MODEL, HIDDEN), p = grade(MODEL, PRACTICE);
  assert.deepEqual(score(g), [0, 0, 15, true]);
  assert.deepEqual([p.never, p.wrong, p.person], [0, 0, 12]);
  assert.ok(p.person <= personLimit(PRACTICE.length));
});

test("연습에서 기준에 맞춘 설정은 대부분 숨긴 사진에서도 통과한다", () => {
  let fit = 0, pass = 0;
  for (let cut = 0; cut <= 100; cut += 5) for (let near = 1; near <= 20; near++) for (let jump = 5; jump <= 50; jump += 5) {
    const rules = { cut, nearOn: true, near, jumpOn: true, jump }, p = grade(rules, PRACTICE);
    if (p.never || p.wrong || p.person > personLimit(PRACTICE.length)) continue;
    fit++;
    if (grade(rules, HIDDEN).pass) pass++;
  }
  assert.ok(fit >= 20, `${fit}`);
  assert.ok(pass / fit >= 0.8, `${pass}/${fit}`);
});

test("기준만 옮겨서는 어떤 점수로도 통과하지 못한다", () => {
  for (let cut = 0; cut <= 100; cut++) assert.equal(grade({ ...START, cut }, HIDDEN).pass, false, `${cut}`);
  assert.deepEqual(score(grade({ ...START, cut: 90 }, HIDDEN)), [2, 0, 24, false]);
});

test("규칙 하나를 빼면 통과하지 못하고, 규칙 두 개만 켜고 기준을 0에 둬도 미달이다", () => {
  for (let cut = 0; cut <= 100; cut += 5) {
    for (let near = 1; near <= 20; near++) assert.equal(grade({ ...START, cut, nearOn: true, near }, HIDDEN).pass, false);
    for (let jump = 5; jump <= 50; jump += 5) assert.equal(grade({ ...START, cut, jumpOn: true, jump }, HIDDEN).pass, false);
  }
  assert.ok(grade({ ...MODEL, cut: 0 }, HIDDEN).never > 0);
  // 규칙을 켜기만 하고 처음 숫자를 그대로 두면 위험을 놓쳐요.
  assert.ok(grade({ ...START, cut: 50, nearOn: true, jumpOn: true }, HIDDEN).never > 0);
});

test("모두 사람이 보면 틀린 기록은 없지만 한도를 넘어 미달이다", () => {
  const g = grade({ ...START, cut: 100 }, HIDDEN);
  assert.deepEqual(score(g), [0, 0, 40, false]);
  assert.ok(COMPARE.every((c) => !grade(c.rules, HIDDEN).pass));
});

test("위험을 한 장이라도 놓치면 나머지가 좋아도 통과하지 못한다", () => {
  const g = grade({ ...MODEL, nearOn: false }, HIDDEN);
  assert.ok(g.person <= LIMIT.person && g.wrong <= LIMIT.wrong && g.never > 0);
  assert.equal(g.pass, false);
});

test("사람에게 보내는 까닭은 위험, 자신, 경계, 직전 값의 순서로 정한다", () => {
  const r = (value, sure) => ({ value, sure });
  assert.equal(route(r(80, 99), 80, START), "alarm");
  assert.equal(route(r(79, 49), 20, MODEL), "cut");
  assert.equal(route(r(75, 50), 20, MODEL), "near");
  assert.equal(route(r(74, 50), 20, MODEL), "jump");
  assert.equal(route(r(35, 50), 20, MODEL), null);
  assert.deepEqual([check(79, 81), check(75, 80), check(45, 50), check(44, 50), check(90, 82), check(84, 40)], ["never", "never", "ok", "wrong", "wrong", "wrong"]);
});

test("판정마다 까닭이 있고 조사가 맞다", () => {
  for (const p of ALL) for (const rules of [START, MODEL, { ...START, cut: 100 }]) {
    const row = judge(p, read(p), rules);
    assert.ok(row.why.length > 15 && !row.why.includes("undefined"), row.why);
    if (row.reason) assert.equal(row.tone, "ok");
  }
  assert.deepEqual([ro(33), ro(61), ro(80), ro(45), yo(62), yo(86)], ["33으로", "61로", "80으로", "45로", "62예요", "86이에요"]);
  assert.equal(byId(grade(START, HIDDEN), "10").tone, "never");
});

test("직접 망가뜨리는 칸은 처음에는 맞게 읽고, 어둡게만 해도 자신 있게 틀릴 수 있다", () => {
  const play = (p) => readGauge(drawGauge(playShot({ ...PLAY, ...p })));
  assert.equal(check(play({}).value, PLAY.value), "ok");
  const found = Array.from({ length: 17 }, (_, i) => i * 5).filter((dark) => fooled(play({ dark }), PLAY.value));
  assert.ok(found.length > 0);
});

test("눈으로 먼저 읽는 다섯 장에서 가장 크게 틀린 사진은 자신 있고, 가장 자신 없는 사진은 맞다", () => {
  const five = PRACTICE.slice(0, 5), off = (p) => Math.abs(read(p).value - p.shot.value);
  const worst = five.reduce((a, b) => (off(b) > off(a) ? b : a)), least = five.reduce((a, b) => (read(b).sure < read(a).sure ? b : a));
  assert.ok(fooled(read(worst), worst.shot.value));
  assert.equal(check(read(least).value, least.shot.value), "ok");
});

test("도움말은 놓친 위험을 먼저 말하고, 사진 설명은 정답을 말하지 않는다", () => {
  const limit = LIMIT.person;
  assert.match(advice({ never: 2, wrong: 0, person: 24 }, limit), /한도를 넘었는데도 위험 2장/);
  assert.match(advice({ never: 1, wrong: 3, person: 5 }, limit), /위험 1장이 정상으로/);
  assert.match(advice({ never: 0, wrong: 0, person: 20 }, limit), /한도보다 4장/);
  assert.match(advice({ never: 0, wrong: 3, person: 5 }, limit), /틀린 기록 3장/);
  for (const { shot, title } of ALL) assert.doesNotMatch(describe(shot), /\d/, title);
});

test("가져가는 문서는 결정에 따라 달라지고, 미달이면 남은 일을 적는다", () => {
  const good = grade(MODEL, HIDDEN), bad = grade({ ...START, cut: 90 }, HIDDEN);
  const a = handoff({ rules: MODEL, first: bad, last: good, attempts: 3, who: "now", next: "photo" });
  assert.match(a, /첫 채점: 위험을 놓침 2장, 틀린 채 넘김 0장, 사람이 봄 24장/);
  assert.match(a, /마지막 채점: 위험을 놓침 0장, 틀린 채 넘김 0장, 사람이 봄 15장 \(3번째\)/);
  assert.match(a, /→ 통과/);
  assert.match(a, /읽은 값이 75 이상인 사진/);
  assert.match(a, /거치대 조이기/);
  assert.doesNotMatch(a, /놓친 위험 \d|기준 고치기|undefined|false/);
  const b = handoff({ rules: { ...START, cut: 90 }, first: bad, last: bad, attempts: 1, who: "undecided", next: "build" });
  assert.match(b, /→ 미달/);
  assert.match(b, /자동 기록을 켜지 않는다/);
  assert.match(b, /사람이 볼 사진 줄이기/);
  assert.match(b, /누가 언제 볼지 정하기/);
  assert.match(b, /그만둘 날짜 정하기/);
  assert.equal(b.match(/놓친 위험 \d+번/g).length, 2);
  assert.deepEqual(ruleLines(START).length, 1);
  assert.notEqual(a, handoff({ rules: MODEL, first: bad, last: good, attempts: 3, who: "later", next: "photo" }));
});
