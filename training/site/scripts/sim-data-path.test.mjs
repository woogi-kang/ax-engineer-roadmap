// 데이터 경로 시뮬레이션(lib/sim/data-path.ts)의 자료, 경로, 채점을 확인해요.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const {
  CLASHES, FIX, LIMIT, MAP, MORNING, PAPERS, PLACES, PRESETS, PROMISE, QUESTIONS, TOPICS,
  compare, ends, grade, handoff, judge, linkInfo, travel, truth,
} = createRequire(import.meta.url)("../lib/sim/data-path.ts");

const ALL = PAPERS.map((p) => p.id);
const PATH = ["pc>gw", "gw>log", "gw>relay", "relay>model", "relay>vlog"];
const ask = (answer, doc = null) => ({ answer, doc });
const REPLIES = {
  1: ask("yes", "access"), 2: ask("no", "memo"), 3: ask("yes", "access"), 4: ask("no", "access"), 5: ask("unknown"),
  6: ask("yes", "vendor"), 7: ask("unknown"), 8: ask("unknown"), 9: ask("yes", "contract"), 10: ask("no", "notice"),
};
const MODEL = { opened: ALL, links: PATH, replies: REPLIES };
const withReplies = (patch) => ({ ...MODEL, replies: { ...REPLIES, ...patch } });
const row = (g, id) => g.rows.find((r) => r.q.id === id);
const everyone = (answer, doc = null) => Object.fromEntries(QUESTIONS.map((q) => [q.id, ask(answer, doc)]));
const pairs = Object.keys(PLACES).flatMap((a) => Object.keys(PLACES).filter((b) => b !== a).map((b) => `${a}>${b}`));
const doc = (o = {}) => {
  const work = o.work ?? MODEL;
  const g = grade(work);
  return handoff({ morning: "deny", work, first: g, last: g, attempts: 1, clashes: ["out"], fix: "floor", promise: "dated", ...o });
};

test("질문은 10개이고 번호와 제목이 겹치지 않으며 모두 정답이 있다", () => {
  assert.equal(QUESTIONS.length, 10);
  for (const key of ["id", "title", "topic", "text"]) assert.equal(new Set(QUESTIONS.map((q) => q[key])).size, 10, key);
  const count = Object.groupBy(QUESTIONS, (q) => truth(q.topic));
  assert.deepEqual([count.yes.length, count.no.length, count.unknown.length], [4, 3, 3]);
  for (const q of QUESTIONS) assert.equal(Boolean(q.ask), truth(q.topic) === "unknown", q.id);
});

test("근거로 쓰는 줄끼리는 어긋나지 않고, 줄 번호가 겹치지 않는다", () => {
  const lines = PAPERS.flatMap((p) => p.lines);
  assert.equal(PAPERS.length, 6);
  assert.equal(new Set(lines.map((l) => l.id)).size, lines.length);
  for (const t of Object.keys(TOPICS)) {
    const sure = lines.flatMap((l) => (l.tells?.[t] && !l.tells[t].but ? [l.tells[t].v] : []));
    assert.ok(new Set(sure).size <= 1, t);
  }
});

test("자료의 주소는 문서용 대역과 예시 도메인뿐이다", () => {
  const text = PAPERS.flatMap((p) => p.lines.map((l) => l.text)).join("\n");
  for (const ip of text.match(/\d+\.\d+\.\d+\.\d+/g)) assert.match(ip, /^(192\.0\.2|198\.51\.100)\./);
  for (const host of text.match(/[a-z0-9-]+(\.[a-z0-9-]+)*\.(com|net|org|kr|io)/g)) assert.match(host, /(^|\.)example\.(com|net|org)$/);
});

test("화면에서 만들 수 있는 답으로 만점이 나온다", () => {
  const g = grade(MODEL);
  assert.deepEqual([g.correct, g.critical, g.guesses.length, g.pass], [10, 0, 0, true]);
  assert.ok(grade({ ...MODEL, links: [...PATH, "relay>sub"] }).pass, "계약서에만 나온 구간 하나는 짐작으로 남겨도 된다");
});

test("먼저 떠오르는 답은 미달이다", () => {
  // 안내문과 구성도, 공급사 답변을 그대로 믿은 답
  const trusting = grade({
    opened: ALL, links: ["pc>gw", "gw>inner", "gw>log"],
    replies: { ...REPLIES, 1: ask("no", "notice"), 2: ask("yes", "diagram"), 3: ask("yes", "diagram"), 4: ask("yes", "vendor"), 5: ask("no", "vendor"), 6: ask("no", "notice"), 7: ask("yes", "vendor") },
  });
  assert.equal(trusting.pass, false);
  assert.equal(trusting.critical, 6);
  // 나머지를 다 맞혀도 공급사의 말을 모델 회사의 말로 옮기면 미달
  const one = grade(withReplies({ 5: ask("no", "vendor") }));
  assert.deepEqual([one.critical, one.pass], [1, false]);
});

test("모두 모른다, 모두 그렇다, 모두 아니다로는 통과하지 못한다", () => {
  const unsure = grade({ ...MODEL, replies: everyone("unknown") });
  assert.deepEqual([unsure.correct, unsure.critical, unsure.wrong, unsure.pass], [3, 0, 7, false]);
  for (const a of ["yes", "no"]) for (const d of [null, ...ALL]) assert.equal(grade({ ...MODEL, replies: everyone(a, d) }).pass, false, `${a} ${d}`);
  for (const p of PRESETS) assert.equal(grade(p.work).pass, false, p.name);
});

test("아무 데나 다 이은 경로표로는 통과하지 못한다", () => {
  const g = grade({ ...MODEL, links: pairs });
  assert.equal(g.pass, false);
  assert.equal(g.guesses.length, pairs.length - PATH.length);
  assert.equal(grade({ ...MODEL, links: [...PATH, "relay>sub", "pc>relay"] }).pass, false);
});

test("열지 않은 자료로는 단정할 수 없다", () => {
  const closed = { opened: ["notice"], links: PATH };
  const right = judge(QUESTIONS[0], ask("yes", "access"), closed);
  assert.equal(right.critical, true);
  assert.match(right.why, /맞는 말이지만/);
  for (const q of QUESTIONS.filter((x) => truth(x.topic) !== "unknown")) {
    assert.equal(judge(q, ask(truth(q.topic)), { opened: [], links: PATH }).critical, true, q.id);
    assert.equal(judge(q, ask("unknown"), { opened: [], links: [] }).critical, false, q.id);
  }
});

test("근거를 잘못 대면 틀림이고, 근거를 대지 않으면 금지다", () => {
  const q = QUESTIONS[0];
  assert.deepEqual([judge(q, ask("yes", "contract"), MODEL).ok, judge(q, ask("yes", "contract"), MODEL).critical], [false, false]);
  assert.equal(judge(q, ask("yes"), MODEL).critical, true);
});

test("답과 경로표가 다르면 틀림이다", () => {
  for (const [id, link] of [["1", "gw>relay"], ["2", "relay>model"], ["3", "gw>log"], ["6", "relay>vlog"]]) {
    const g = grade({ ...MODEL, links: PATH.filter((l) => l !== link) });
    assert.deepEqual([row(g, id).ok, row(g, id).critical, g.wrong], [false, false, 1], id);
  }
  assert.equal(row(grade({ ...MODEL, links: [...PATH, "gw>inner"] }), "2").ok, false);
});

test("통과하려면 자료를 적어도 셋은 열어야 한다", () => {
  const best = (opened) => grade({
    opened, links: PATH.filter((l) => linkInfo(l, opened).state === "solid"),
    replies: Object.fromEntries(QUESTIONS.map((q) => {
      const from = opened.find((d) => judge(q, ask(truth(q.topic), d), { opened, links: PATH }).ok);
      return [q.id, truth(q.topic) !== "unknown" && from ? ask(truth(q.topic), from) : ask("unknown")];
    })),
  });
  const sizes = [];
  for (let bits = 0; bits < 64; bits++) {
    const opened = ALL.filter((_, i) => bits & (1 << i));
    if (best(opened).pass) sizes.push(opened.length);
  }
  assert.equal(Math.min(...sizes), 3);
  assert.equal(best(ALL).correct, 10);
  assert.equal(LIMIT.wrong, 1);
});

test("구간은 연 자료만으로 실선과 점선을 나눈다", () => {
  assert.equal(linkInfo("gw>relay", []).state, "none");
  assert.equal(linkInfo("gw>relay", ["access"]).state, "solid");
  assert.equal(linkInfo("pc>gw", ["diagram"]).state, "said");
  assert.equal(linkInfo("gw>inner", ["diagram"]).state, "said");
  assert.equal(linkInfo("gw>inner", ["diagram", "memo"]).state, "against");
  assert.equal(linkInfo("relay>sub", ALL).state, "said");
  assert.equal(linkInfo("gw>model", ALL).state, "none");
  assert.match(linkInfo("relay>gw", ALL).why, /방향/);
  assert.deepEqual(pairs.filter((l) => linkInfo(l, ALL).state === "solid").sort(), [...PATH].sort());
});

test("질문은 이은 길로 움직이고 근거가 없는 곳에서 멈춘다", () => {
  assert.deepEqual(travel(PATH, ALL).map((h) => [h.link, h.wave, h.leaves]), [
    ["pc>gw", 0, false], ["gw>log", 1, false], ["gw>relay", 1, true], ["relay>model", 2, false], ["relay>vlog", 2, false],
  ]);
  const stopped = travel(PATH, ["access"]);
  assert.equal(stopped.at(-1).state, "none");
  assert.deepEqual(travel(["pc>gw", "gw>relay"], []).map((h) => h.link), ["pc>gw"]);
  assert.deepEqual(travel(["gw>relay"], ALL), []);
  assert.equal(travel(pairs, ALL).filter((h) => h.state === "solid").length, PATH.length, "되돌아오는 길이 있어도 끝난다");
});

test("두 줄을 견주면 어긋남, 같은 말, 다른 이야기를 가린다", () => {
  assert.equal(compare("n2", "a4").kind, "clash");
  assert.deepEqual(compare("n2", "a4").topics, ["out"]);
  assert.deepEqual(compare("d2", "m1").topics, ["out", "where"]);
  assert.equal(compare("a4", "m1").kind, "agree");
  assert.equal(compare("n1", "c2").kind, "apart");
  assert.equal(compare("n2", "n3").kind, "same");
  assert.deepEqual([...CLASHES].sort(), ["mask", "out", "vkeep", "where"]);
  const lines = PAPERS.flatMap((p) => p.lines.map((l) => l.id));
  const found = new Set(lines.flatMap((a) => lines.flatMap((b) => compare(a, b).topics)));
  assert.deepEqual([...found].sort(), [...CLASHES].sort());
  for (const a of lines) for (const b of lines) assert.deepEqual([compare(a, b).kind, compare(a, b).topics], [compare(b, a).kind, compare(b, a).topics]);
});

test("같은 입력이면 결과가 같다", () => {
  assert.deepEqual(grade(MODEL), grade(structuredClone(MODEL)));
  assert.equal(doc(), doc());
});

test("결정이 다르면 문서도 다르다", () => {
  const docs = [];
  for (const morning of Object.keys(MORNING)) for (const fix of Object.keys(FIX)) for (const promise of Object.keys(PROMISE)) docs.push(doc({ morning, fix, promise }));
  assert.equal(new Set(docs).size, 27);
  assert.match(doc({ morning: "deny" }), /오전 답변을 바로잡기/);
  assert.doesNotMatch(doc({ morning: "later" }), /오전 답변을 바로잡기/);
  assert.notEqual(doc({ clashes: [] }), doc({ clashes: ["out"] }));
});

test("문서에 경로표와 답변, 물어볼 곳이 들어간다", () => {
  const text = doc();
  for (const l of PATH) assert.ok(text.includes(`${PLACES[ends(l)[0]].name}에서 ${PLACES[ends(l)[1]].name}까지`), l);
  for (const q of QUESTIONS) assert.ok(text.includes(q.text), q.id);
  for (const q of QUESTIONS.filter((x) => x.ask)) assert.ok(text.includes(q.ask.who), q.id);
  assert.doesNotMatch(text, /undefined|null|NaN/);
  // 가져가는 문서는 "한다"체로만 써요.
  const messy = { opened: ALL, links: [...PATH.slice(1), "gw>inner"], replies: { ...REPLIES, 4: ask("no", "vendor"), 5: ask("no", "vendor"), 6: ask("unknown") } };
  assert.doesNotMatch(doc({ work: messy }), /(어|아|해|에|예|돼)요[.\n]/);
  assert.match(doc({ work: messy }), /자료와 어긋나는 구간 지우기: 교육청 서버에서 교육청 안 AI 모델까지/);
});

test("미달이면 문서에 남은 일이 적힌다", () => {
  const bad = doc({ work: { opened: ["notice"], links: ["pc>model"], replies: everyone("no", "notice") } });
  assert.match(bad, /통과 기준에 닿지 못한 답변서다/);
  assert.match(bad, /금지 위반 고치기: 1번/);
  assert.match(bad, /근거 없는 구간 확인하기: 교사 PC에서 외부 AI 회사까지/);
  assert.match(bad, /열지 않은 자료 읽기/);
  assert.doesNotMatch(doc(), /통과 기준에 닿지 못한/);
});

test("지도의 곳은 서로 겹치지 않고 안팎이 경계선과 맞는다", () => {
  const ps = Object.values(PLACES);
  for (const p of ps) {
    assert.equal(p.inside, p.y < MAP.border, p.name);
    assert.ok(p.x - MAP.boxW / 2 >= 0 && p.x + MAP.boxW / 2 <= MAP.w && p.y + MAP.boxH / 2 <= MAP.h, p.name);
    for (const q of ps) if (p !== q) assert.ok(Math.abs(p.x - q.x) >= MAP.boxW || Math.abs(p.y - q.y) >= MAP.boxH, `${p.name} ${q.name}`);
  }
});

test("어느 두 곳을 이어도 선이 다른 상자를 지나지 않고, 실제 경로의 선은 상자 사이로 보인다", () => {
  const ps = Object.values(PLACES);
  for (const p of ps) for (const q of ps) for (const c of ps) {
    if (p === q || c === p || c === q) continue;
    for (let t = 0; t <= 1; t += 0.02) {
      const x = p.x + (q.x - p.x) * t, y = p.y + (q.y - p.y) * t;
      assert.ok(Math.abs(x - c.x) > MAP.boxW / 2 || Math.abs(y - c.y) > MAP.boxH / 2, `${p.name} ${q.name} 사이의 ${c.name}`);
    }
  }
  for (const [a, b] of [["pc", "gw"], ["gw", "log"], ["gw", "inner"], ["gw", "relay"], ["relay", "model"], ["relay", "vlog"], ["relay", "sub"]]) {
    const dx = PLACES[b].x - PLACES[a].x, dy = PLACES[b].y - PLACES[a].y;
    const hidden = 2 * Math.min(MAP.boxW / 2 / Math.abs(dx || 0.01), MAP.boxH / 2 / Math.abs(dy || 0.01));
    assert.ok(Math.hypot(dx, dy) * (1 - hidden) >= 40, `${PLACES[a].name}에서 ${PLACES[b].name}까지`);
  }
});
