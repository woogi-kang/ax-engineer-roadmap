// React 장면 기록기와 정답 검사기의 시험이에요. 브라우저에서 같은 코드를 돌린 결과와 맞춰 본 값만 적었어요.
import assert from "node:assert/strict";
import { test, after } from "node:test";
import { record } from "./react-tape.mjs";
import { fill, josa, mismatch } from "../lib/react-scene.ts";

const scene = (code, steps, more = {}) => ({ scene: "react", knobs: [], view: ["screen", "vars", "queue", "comps"], mount: "App", code: code.trim().split("\n"), steps, cases: [{ set: {} }], ...more });
const play = async (...a) => (await record(scene(...a)))[""];
const rows = (f) => f.screen.filter((x) => x.kind === "text").map((x) => x.text);
const calls = (f) => f.comps.filter((c) => c.times).map((c) => `${c.name} ${c.times}`);
after(() => setTimeout(() => process.exit(), 50).unref());

test("set 함수를 여러 곳에서 불러도 부른 자리의 코드를 적어요", async () => {
  const f = await play(`
function App() {
  const [cart, setCart] = useState<string[]>([]);
  return (<div><p>{cart.length}개</p><button onClick={() => setCart([...cart, "모카"])}>담기</button><button onClick={() => setCart([])}>비우기</button></div>);
}`, [{ do: [{ click: "담기" }], at: "commit" }, { at: "end" }, { do: [{ click: "비우기" }], at: "commit" }]);
  assert.deepEqual(f[1].queue, [{ code: 'setCart([...cart, "모카"])', value: '["모카"]', from: "[]", to: '["모카"]' }]);
  assert.equal(f[3].queue[0].code, "setCart([])");
});

test("set 함수를 대괄호에 적은 effect와 children은 이유 없이 다시 돌지 않아요", async () => {
  const f = await play(`
function App() {
  return (<Box><Menu name="모카" /></Box>);
}
function Box({ children }) {
  const [open, setOpen] = useState(false);
  useEffect(() => { console.log("준비"); }, [setOpen]);
  return (<div><button onClick={() => setOpen(!open)}>접기</button>{children}</div>);
}
function Menu({ name }) {
  return (<p>{name}</p>);
}`, [{ do: [{ click: "접기" }], at: "end" }], { view: ["screen", "comps"] });
  assert.deepEqual(calls(f[1]), ["Box 1"]);
  assert.deepEqual(f[1].log, ["준비"]);
});

test("key가 번호면 첫 줄을 지워도 수량이 자리에 남고, 이름은 새로 적어요", async () => {
  const f = await play(`
function App() {
  const [list, setList] = useState(["라떼", "모카"]);
  return (<div><button onClick={() => setList(list.slice(1))}>지우기</button>{list.map((n, i) => <Card key={i} name={n} />)}</div>);
}
function Card({ name }) {
  const [qty, setQty] = useState(0);
  return (<div>{name} {qty}잔 <button onClick={() => setQty(qty + 1)}>+</button></div>);
}`, [{ do: [{ click: "+", in: "라떼" }], at: "end" }, { do: [{ click: "지우기" }], at: "end" }], { view: ["screen", "comps"] });
  assert.deepEqual(rows(f[2]), ["모카 1잔"]);
  assert.deepEqual(calls(f[2]), ["App 1", "Card 모카 1"]);
});

test("useEffect가 부른 set은 다음 그리기로 나뉘어요", async () => {
  const f = await play(`
function App() {
  const [items, setItems] = useState(1);
  const [total, setTotal] = useState(4500);
  useEffect(() => {
    setTotal(items * 4500);
  }, [items]);
  return (<div><p>{items}잔 {total}원</p><button onClick={() => setItems(items + 1)}>+</button></div>);
}`, [{ do: [{ click: "+" }], at: "commit" }, { at: 5 }, { at: "commit" }], { read: ["items", "total"] });
  assert.deepEqual(f.slice(1).map((x) => rows(x)[0]), ["2잔 4500원", "2잔 4500원", "2잔 9000원"]);
  assert.deepEqual(f[3].vars, [["items", "2"], ["total", "9000"]]);
});

test("시계는 wait로 보낸 만큼만 가고, 가짜 fetch와 localStorage를 써요", async () => {
  const f = await play(`
import { useEffect, useState } from "react";
export default function App() {
  const [msg, setMsg] = useState(localStorage.getItem("인사") ?? "불러오는 중");
  useEffect(() => {
    async function load() {
      try {
        const res = await fetch("/menus.json");
        setMsg((await res.json()).length + "개");
      } catch (err) {
        console.error(err);
      }
    }
    load();
  }, []);
  return (<><p>{msg}</p></>);
}`, [{ do: [{ wait: 400 }], at: "end" }, { do: [{ wait: 100 }], at: "end" }], { view: ["screen"], storage: { 인사: "어서 오세요" }, fetch: { "/menus.json": { json: [1, 2], wait: 500 } } });
  assert.deepEqual(f.map((x) => rows(x)[0]), ["어서 오세요", "어서 오세요", "2개"]);
});

test("짐작할 수 없으면 까닭을 적고 멈춰요", async () => {
  const two = `
function App() {
  const [qty, setQty] = useState(0);
  return (<div><p>{qty}잔</p><button onClick={() => setQty(qty + 1)}>+</button><button onClick={() => setQty(0)}>+</button></div>);
}`;
  const end = (a) => [{ do: [a], at: "end" }];
  await assert.rejects(play(two, end({ click: "+" })), /'\+' 버튼이 2개/);
  await assert.rejects(play(two, end({ press: "+" })), /모르는 조작/);
  await assert.rejects(play(two, end({ wait: 1 }), { read: ["qyt"] }), /qyt을 만드는 곳이 코드에 없어요/);
  await assert.rejects(play(two, [{ at: 9 }]), /1~4번 줄까지/);
  await assert.rejects(play(two.replace("return (", "useEffect(() => { setQty((p) => p + 1); });\n  return ("), end({ wait: 1 })), /Maximum update depth|끝없이/);
  await assert.rejects(play(`function App() {\n  return (<p>x<input type="checkbox" /></p>);\n}`, end({ wait: 1 })), /checkbox/);
  await assert.rejects(play(`function App() {\n  window.scrollTo(0, 0);\n  return (<p>x</p>);\n}`, end({ wait: 1 })), /window\.scrollTo/);
});

test("정답 검사는 다른 보기로도 통과하는 expect를 막아요", () => {
  const frame = (o) => ({ vars: [], queue: [], comps: [], screen: [], title: "", log: [], ...o });
  const text = (...t) => frame({ screen: t.map((x, id) => ({ id, kind: "text", text: x })) });
  const q = (answer, expect, options = ["1잔", "2잔", "11잔"]) => ({ options, answer, expect });
  assert.equal(mismatch(q("1잔", { screen: "모카 1잔이에요" }), text("모카 1잔이에요")), "");
  assert.match(mismatch(q("1잔", { screen: "모카 11잔" }), text("모카 11잔")), /정답 "1잔"이/);
  assert.match(mismatch(q("1잔", { screen: "1잔 2잔" }), text("1잔 2잔")), /다른 보기 "2잔"/);
  assert.match(mismatch(q("우리 카페", { title: "모 찾는 중 - 우리 카페" }, ["우리 카페", "모 찾는 중 - 우리 카페"]), frame({ title: "모 찾는 중 - 우리 카페" })), /다른 보기/);
  assert.match(mismatch(q("1잔", { sreen: "1잔" }), text("1잔")), /모르는 이름/);
  assert.match(mismatch(q("1잔", { rows: { "1잔": ["1잔"] } }), text("1잔")), /보기마다/);
  const each = { rows: { "1잔": ["1잔"], "2잔": ["2잔"], "11잔": null } };
  assert.equal(mismatch(q("1잔", each), text("1잔")), "");
  assert.match(mismatch(q("2잔", each), text("1잔")), /rows의 정답/);
});

test("{로그}는 그 단계에 찍힌 줄만 써요", () => {
  const f = (log) => ({ vars: [], queue: [], comps: [], screen: [], title: "", log });
  assert.equal(fill("{로그}", {}, f(["a", "b"]), f(["a"])), "b");
  assert.equal(fill("{로그}", {}, f(["a"]), f(["a"])), "{로그}");
});

test("조사는 끝소리를 읽는 대로 골라요", () => {
  const end = (word) => josa(word, "이에요", "예요");
  assert.deepEqual(["올라감", "안 생겨요", "6,000원", "0", "9999"].map(end), ["이에요", "예요", "이에요", "이에요", "예요"]);
  assert.deepEqual(["100%, 50%", "None", "'--min'", "True", "hello"].map(end), ["예요", "이에요", "이에요", "예요", "예요"]);
  assert.deepEqual(["3", "4", "1", "label", "min"].map((word) => josa(word, "으로", "로")), ["으로", "로", "로", "로", "으로"]);
});
