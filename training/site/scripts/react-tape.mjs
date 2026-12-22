// React 장면(content/experiments/*.json의 scene "react")을 실제 React로 돌려 단계별 값을 기록해요.
// react-instrument.mjs가 장면 코드에 표시를 끼우고, 여기서는 컴포넌트와 useState를 감싸서
// "누가 언제 불렸는지, 요청이 언제 쌓였는지"를 적어요. 화면 읽기, 버튼 찾기, 가짜 시계는 react-stage.mjs에 있어요.
// StrictMode는 켜지 않아요. 두 번 불리는 것까지 보이면 순서를 읽기 어려워서, 그 차이는 장면의 foot에 적어요.
import { format, isDeepStrictEqual } from "node:util";
import { installDom, click, type } from "./tiny-dom.mjs";
import { instrument } from "./react-instrument.mjs";
import { findButton, findInput, makeClock, rowsOf, sceneWorld, show } from "./react-stage.mjs";
import { actionsOf, caseKey, codeOf, stepsOf } from "../lib/react-scene.ts";

// production으로 돌리면 경고가 안 나와요. 경고도 잡으려고 development로 둬요.
if (process.env.NODE_ENV === "production") process.env.NODE_ENV = "development";
let onError = () => {};
const document = installDom((e) => onError(e));
const React = (await import("react")).default;
const { createRoot } = await import("react-dom/client");

const MAX_CALLS = 2000;

async function recordCase(scene, set) {
  const steps = [...stepsOf(scene, set), ...(scene.again ? [scene.again] : [])];
  const js = instrument({ setup: scene.setup, code: codeOf(scene, set), mount: scene.mount, read: scene.read, stops: steps.map((s) => s.at).filter((a) => typeof a === "number") });

  const tape = [];
  const comps = new Map();
  const log = [];
  const errors = [];
  const setters = new WeakSet();
  const clock = makeClock();
  let vars = [];
  let shownBy = null; // vars를 적은 컴포넌트
  let queue = [];
  let via = null; // 지금 set 함수를 부른 코드 글자
  let current = null; // 지금 실행 중인 컴포넌트 함수
  let seq = 0;
  let order = 0;
  let calls = 0; // 컴포넌트 함수를 부른 횟수. 값이 그대로면 같은 그리기예요.
  let beat = 0;
  document.title = "my-cafe";
  const host = document.createElement("div");
  onError = (e) => errors.push(String(e));
  const check = () => { if (errors.length) throw new Error("React가 오류나 경고를 냈어요 → " + errors[0]); };

  /** 다시 그리기와 effect가 모두 끝날 때까지 기다려요. */
  const settle = async () => {
    for (let quiet = 0; quiet < 4; ) {
      const was = beat;
      await new Promise((r) => setTimeout(r, 1));
      check();
      if (calls > MAX_CALLS) throw new Error(`컴포넌트 함수가 ${MAX_CALLS}번 넘게 불렸어요. 끝없이 다시 그리는 코드인지 보세요.`);
      quiet = was === beat ? quiet + 1 : 0;
    }
  };

  const ids = new WeakMap();
  let nextId = 0;
  const idOf = (el, part) => {
    if (!ids.has(el)) ids.set(el, []);
    return (ids.get(el)[part] ??= ++nextId);
  };
  const snap = (tag) => {
    beat++;
    const list = [...comps.values()].filter((c) => c.on);
    // 부모 아래에 자식을 그린 순서대로 늘어놓아요.
    const tree = (parent) => list.filter((c) => c.parent === parent).sort((a, b) => a.order - b.order).flatMap((c) => [c, ...tree(c.id)]);
    tape.push({
      tag,
      calls,
      frame: {
        vars: vars.map((v) => [...v]),
        queue: queue.map(({ code, value, from, to }) => ({ code, ...(value === undefined ? {} : { value }), ...(to === undefined ? {} : { from, to }) })),
        comps: tree(0).map((c) => ({ id: c.id, name: c.name, depth: c.depth, times: c.times, state: c.state.map((s) => [s.name, show(s.value)]) })),
        screen: rowsOf(host).map(({ el, part, ...row }) => ({ id: idOf(el, part), ...row })),
        title: document.title,
        log: [...log],
      },
    });
  };

  const __vars = (me, thunks) => {
    vars = [];
    shownBy = me;
    for (const [n, f] of Object.entries(thunks)) {
      try { vars.push([n, show(f())]); } catch (e) { if (!(e instanceof ReferenceError)) throw e; /* 아직 만들기 전인 이름이에요 */ }
    }
  };
  const __mark = (line, me, thunks) => {
    if (thunks) __vars(me, thunks);
    snap(line);
  };
  const __self = () => current?.c ?? null;

  const Parent = React.createContext({ id: 0, depth: -1 });
  const wrapped = new Map();
  const wrap = (fn) => {
    if (wrapped.has(fn)) return wrapped.get(fn);
    const W = (props) => {
      const up = React.useContext(Parent);
      const me = React.useRef(null);
      if (!me.current) {
        const id = ++seq;
        me.current = { id, parent: up.id, depth: up.depth + 1, times: 0, order: 0, on: false, state: [], self: { id, depth: up.depth + 1 } };
        comps.set(id, me.current);
      }
      const c = me.current;
      const tag = [props.name, props.title, props.label].find((x) => typeof x === "string");
      c.name = fn.name + (tag ? " " + tag : "");
      c.times++;
      calls++;
      beat++;
      if (calls > MAX_CALLS * 2) throw new Error("끝없이 다시 그리는 코드예요.");
      // 부모가 다시 불려서 온 것이면 자리도 다시 매겨요. 혼자 불렸으면 원래 자리를 지켜요.
      const parent = comps.get(up.id);
      if (!parent || parent.times !== c.seenParent) c.order = ++order;
      c.seenParent = parent?.times;
      const before = current;
      current = { c, i: 0 };
      let out;
      try { out = fn(props); } finally { current = before; }
      React.useLayoutEffect(() => { c.on = true; return () => { c.on = false; }; }, [c]);
      React.useLayoutEffect(() => { snap("commit"); });
      // value가 매번 새 객체면 자식이 이유 없이 다시 불려요. 컴포넌트마다 하나를 만들어 계속 써요.
      return React.createElement(Parent.Provider, { value: c.self }, out);
    };
    Object.defineProperty(W, "name", { value: fn.name }); // 경고 글에 원래 이름이 나와요.
    wrapped.set(fn, W);
    return W;
  };
  const __h = (t, p, ...kids) => React.createElement(typeof t === "function" ? wrap(t) : t, p, ...kids);

  const __useState = (name, setName) => (init) => {
    if (!current) throw new Error("useState는 컴포넌트 함수 안에서 불러야 해요.");
    const { c } = current;
    const i = current.i++;
    const [value, set0] = React.useState(init);
    const slot = (c.state[i] ??= { name, value });
    // 쌓인 요청을 React가 처리한 결과를 적어요. 계산(함수)은 React가 실제로 부른 때의 결과를 써요.
    let at = slot.value;
    const mine = queue.filter((q) => q.slot === slot && q.to === undefined);
    for (const q of mine) {
      q.from = show(at);
      at = q.ran ? q.ran.out : q.next;
      q.to = show(at);
    }
    if (mine.length && !Object.is(at, value)) throw new Error(`기록한 계산(${show(at)})과 React가 준 값(${show(value)})이 달라요.`);
    slot.value = value;
    // 진짜 set 함수처럼 다시 그려도 같은 함수여야 해요. 대괄호에 적은 effect가 더 돌지 않아요.
    if (!slot.set) {
      slot.set = (next) => {
        const q = { slot, code: via ?? `${setName}(${show(next)})`, next };
        queue.push(q);
        beat++;
        if (typeof next !== "function") { q.value = show(next); return set0(next); }
        return set0((prev) => { const out = next(prev); q.ran = { out }; return out; });
      };
      setters.add(slot.set);
    }
    return [value, slot.set];
  };
  const __at = (code, fn) => (setters.has(fn) ? (next) => { via = code; try { return fn(next); } finally { via = null; } } : fn);

  const act = async (a) => {
    const keys = Object.keys(a).filter((k) => k !== "in").join();
    if (keys === "click") click(findButton(host, a.click, a.in));
    else if (keys === "type") type(findInput(host, a.in), a.type);
    else if (keys === "wait" && a.wait > 0) await clock.advance(a.wait, settle);
    else throw new Error(`모르는 조작이에요 → ${JSON.stringify(a)}. click, type, wait만 쓸 수 있어요.`);
    await settle();
    await clock.advance(0, settle); // setTimeout(할 일, 0)은 기다리지 않아도 이어서 돌아요.
  };

  const world = sceneWorld({ React, document, scene, clock, log, complain: (m) => errors.push(m), show });
  const tools = { __h, __vars, __mark, __self, __useState, __at, ...world };
  const realError = console.error;
  console.error = (...a) => errors.push(format(...a).trim().slice(0, 300));
  let root;
  try {
    const Mount = new Function(...Object.keys(tools), js)(...Object.values(tools));
    document.body.appendChild(host);
    root = createRoot(host, { onUncaughtError: (e) => errors.push(String(e)) });
    root.render(__h(Mount, null));
    await settle();
    queue = [];
    snap("end");

    const frames = [];
    const seen = new Map();
    const keep = ({ frame }, where) => {
      const f = structuredClone(frame);
      for (const c of f.comps) { const t = c.times; c.times = t - (seen.get(c.id) ?? 0); seen.set(c.id, t); }
      if (scene.read?.length && shownBy && [...comps.values()].filter((c) => c.on && c.name.split(" ")[0] === shownBy.name.split(" ")[0]).length > 1) throw new Error(`${where}: read로 볼 ${shownBy.name.split(" ")[0]}가 화면에 여러 개라 어느 쪽 값인지 정할 수 없어요.`);
      // 그림에 안 쓰는 칸은 비워서 파일을 줄여요. 화면과 탭 제목은 늘 남겨요.
      for (const panel of ["vars", "queue", "comps"]) if (!scene.view.includes(panel)) f[panel] = [];
      frames.push(f);
    };
    const rest = (f) => ({ ...f, queue: [], ...(scene.view.includes("vars") ? {} : { vars: [] }), ...(scene.view.includes("comps") ? {} : { comps: [] }) });
    let last = tape.at(-1).frame;
    keep(tape.at(-1), "시작");
    let pos = tape.length;
    for (const [n, step] of steps.entries()) {
      const where = `${n + 1}단계`;
      const todo = actionsOf(step, set);
      // 앞 조작에서 일어난 일을 다 보여 주기 전에 다음 조작으로 넘어가면, 못 본 변화가 이 단계에 섞여요.
      if (todo.length && !isDeepStrictEqual(rest(tape.at(-1).frame), rest(last))) throw new Error(`${where}: 앞 조작이 끝난 화면(at "end")을 보여 주지 않고 다음 조작을 시작했어요.`);
      for (const [i, a] of todo.entries()) {
        // 조작이 여럿이면 마지막 조작의 순서만 따라가요. 앞 조작은 준비예요.
        if (i === todo.length - 1) { queue = []; pos = tape.length; snap("event"); }
        try { await act(a); } catch (e) { throw new Error(`${where}: ${e.message}`, { cause: e }); }
      }
      if (todo.length) { queue = []; snap("end"); }
      let k = tape.findIndex((t, i) => i >= pos && t.tag === step.at);
      if (k < 0) throw new Error(`${where}의 at ${step.at}에 닿지 않았어요. 지나간 순간: ${tape.slice(pos).map((t) => t.tag).join(", ") || "없음"}`);
      // 화면을 한 번 고칠 때 컴포넌트마다 commit이 찍혀요. 같은 그리기의 마지막 것을 써요.
      while (step.at === "commit" && tape[k + 1]?.tag === "commit" && tape[k + 1].calls === tape[k].calls) k++;
      last = tape[k].frame;
      keep(tape[k], where);
      pos = k + 1;
    }
    check();
    return frames;
  } finally {
    root?.unmount();
    await new Promise((r) => setTimeout(r, 5));
    host.parentNode?.removeChild(host);
    console.error = realError;
    onError = () => {};
  }
}

/** 장면 하나를 모든 조건으로 돌려요. */
export async function record(scene) {
  const out = {};
  for (const c of scene.cases) {
    try { out[caseKey(scene, c.set)] = await recordCase(scene, c.set); } catch (e) { throw new Error(`조건 ${caseKey(scene, c.set)}, ${e.message}`, { cause: e }); }
  }
  return out;
}
