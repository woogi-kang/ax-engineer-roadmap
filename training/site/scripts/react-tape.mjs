// React 장면(content/experiments/*.json의 scene "react")을 실제 React로 돌려 단계별 값을 기록해요.
// 장면 코드에 줄 표시만 끼워 넣고, useState와 컴포넌트를 감싸서 "누가 언제 불렸는지, 요청이 언제 쌓였는지"를 적어요.
// StrictMode는 켜지 않아요. 두 번 불리는 것까지 보이면 순서를 읽기 어려워서, 그 차이는 장면의 foot에 적어요.
import { transform } from "sucrase";
import { installDom, click, type, all } from "./tiny-dom.mjs";
import { actionsOf, codeOf } from "../lib/react-scene.ts";

// production으로 돌리면 경고가 안 나와요. 경고도 잡으려고 development로 둬요.
if (process.env.NODE_ENV === "production") process.env.NODE_ENV = "development";
const document = installDom();
const React = (await import("react")).default;
const { createRoot } = await import("react-dom/client");

const show = (v) => (typeof v === "function" ? "함수" : v === undefined ? "undefined" : typeof v === "object" && v !== null ? JSON.stringify(v) : typeof v === "string" ? `"${v}"` : String(v));
const settle = async () => { for (let i = 0; i < 6; i++) await new Promise((r) => setTimeout(r, 1)); };

/** 줄 끝에 표시를 끼워요. 표시한 줄은 한 줄로 끝나는 문장이어야 해요. */
function mark(code, lines, read) {
  const vars = read.map((n) => `${JSON.stringify(n)}: () => ${n}`).join(", ");
  return code.map((l, i) => {
    if (!lines.has(i + 1)) return l;
    if (!l.trimEnd().endsWith(";")) throw new Error(`${i + 1}번 줄은 ;로 끝나는 한 줄 문장이어야 해요 → ${l.trim()}`);
    return `${l} __mark(${i + 1}, { ${vars} });`;
  }).join("\n");
}

/** 한 줄에서 set 함수 부르는 부분만 괄호 짝을 맞춰 꺼내요. 예) setQty((prev) => prev + 1) */
function callsIn(line, setter) {
  const out = [];
  for (let at = line.indexOf(setter + "("); at >= 0; at = line.indexOf(setter + "(", at + 1)) {
    let depth = 0;
    let end = at + setter.length;
    do { if (line[end] === "(") depth++; if (line[end] === ")") depth--; end++; } while (depth && end < line.length);
    out.push(line.slice(at, end));
  }
  return out;
}

async function recordCase(scene, set) {
  const code = codeOf(scene, set);
  const read = scene.read ?? [];
  const firstState = code.findIndex((l) => l.includes("useState(")) + 1;
  const lines = new Set([...(read.length ? [firstState] : []), ...[...scene.steps, ...(scene.again ? [scene.again] : [])].map((s) => s.at).filter((a) => typeof a === "number")]);
  const setters = {}; // 컴포넌트마다 useState 이름과, 그 set 함수를 부르는 코드를 적힌 순서대로 적어 둬요.
  let owner = "";
  for (const l of code) {
    owner = l.match(/^(?:export default )?function (\w+)/)?.[1] ?? owner;
    const m = l.match(/const \[(\w+), (\w+)\] = useState/);
    if (m) (setters[owner] ??= []).push({ name: m[1], calls: code.flatMap((x) => callsIn(x, m[2])) });
  }

  const tape = [];
  const comps = new Map();
  const log = [];
  let vars = [];
  let queue = [];
  let used = {};
  let seq = 0;
  let order = 0;
  let current = null;
  const errors = [];
  document.title = "my-cafe";
  const ids = new WeakMap();
  let nextId = 0;
  const idOf = (n) => { if (!ids.has(n)) ids.set(n, ++nextId); return ids.get(n); };
  const host = document.createElement("div");

  const screen = () => {
    const out = [];
    const walk = (el) => {
      if (el.nodeName === "INPUT") return void out.push({ id: idOf(el), kind: "input", text: el.value || el.getAttribute("placeholder") || "" });
      if (el.nodeName === "BUTTON") return void out.push({ id: idOf(el), kind: "button", text: el.textContent });
      const own = el.childNodes.filter((c) => c.nodeType === 3).map((c) => c.nodeValue).join("").trim();
      if (own) out.push({ id: idOf(el), kind: "text", text: own });
      el.childNodes.filter((c) => c.nodeType === 1).forEach(walk);
    };
    walk(host);
    return out;
  };
  const snap = (tag) => {
    const list = [...comps.values()].filter((c) => c.on);
    // 부모 아래에 자식을 그린 순서대로 늘어놓아요.
    const tree = (parent) => list.filter((c) => c.parent === parent).sort((a, b) => a.order - b.order).flatMap((c) => [c, ...tree(c.id)]);
    tape.push({
      tag,
      frame: {
        vars: vars.map((v) => [...v]),
        queue: queue.map((q) => ({ ...q })),
        comps: tree(0).map((c) => ({ id: c.id, name: c.name, depth: c.depth, times: c.times, state: c.state.map((s) => [s.name, show(s.value)]) })),
        screen: screen(),
        title: document.title,
        log: [...log],
      },
    });
  };
  const __mark = (line, thunks) => {
    vars = [];
    for (const [n, f] of Object.entries(thunks)) { try { vars.push([n, show(f())]); } catch { /* 아직 만들기 전인 이름이에요 */ } }
    snap(line);
  };

  const Parent = React.createContext({ id: 0, depth: -1 });
  const wrapped = new Map();
  const wrap = (fn) => {
    if (wrapped.has(fn)) return wrapped.get(fn);
    const W = (props) => {
      const up = React.useContext(Parent);
      const me = React.useRef(null);
      if (!me.current) {
        me.current = { id: ++seq, name: fn.name + (props.name ? " " + props.name : ""), parent: up.id, depth: up.depth + 1, times: 0, order: 0, on: false, state: [] };
        comps.set(me.current.id, me.current);
      }
      const c = me.current;
      c.times++;
      // 부모가 다시 불려서 온 것이면 자리도 다시 매겨요. 혼자 불렸으면 원래 자리를 지켜요.
      const parent = comps.get(up.id);
      if (!parent || parent.times !== c.seenParent) c.order = ++order;
      c.seenParent = parent?.times;
      const before = current;
      current = { c, i: 0, names: setters[fn.name] ?? [] };
      const out = fn(props);
      current = before;
      React.useLayoutEffect(() => { c.on = true; return () => { c.on = false; }; }, [c]);
      React.useLayoutEffect(() => { snap("commit"); });
      return React.createElement(Parent.Provider, { value: { id: c.id, depth: c.depth } }, out);
    };
    wrapped.set(fn, W);
    return W;
  };
  const useState = (init) => {
    const { c, i, names } = current;
    current.i++;
    const [value, set0] = React.useState(init);
    const meta = names[i];
    const slot = (c.state[i] ??= { name: meta.name, value });
    // 쌓인 요청을 React가 처리한 결과를 적어요. 값이면 그 값으로, 함수면 앞 결과를 받아 계산한 값으로 이어져요.
    const mine = queue.filter((q) => q.slot === `${c.id}.${i}` && q.to === undefined);
    let at = slot.value;
    for (const q of mine) {
      q.from = show(at);
      at = q.fn ? q.fn(at) : q.next;
      q.to = show(at);
    }
    if (mine.length && !Object.is(at, value)) throw new Error(`기록한 계산(${show(at)})과 React가 준 값(${show(value)})이 달라요.`);
    slot.value = value;
    const set1 = (next) => {
      const fn = typeof next === "function" ? next : undefined;
      const text = meta.calls[(used[meta.name] ?? 0) % meta.calls.length];
      used[meta.name] = (used[meta.name] ?? 0) + 1;
      queue.push({ slot: `${c.id}.${i}`, code: text, fn, next, ...(fn ? {} : { value: show(next) }) });
      set0(next);
    };
    return [value, set1];
  };
  const h = (t, p, ...kids) => React.createElement(typeof t === "function" ? wrap(t) : t, p, ...kids);
  const source = [...(scene.setup ?? []), mark(code, lines, read), `return ${scene.mount};`].join("\n");
  const js = transform(source, { transforms: ["typescript", "jsx"], jsxRuntime: "classic", jsxPragma: "__h", production: true }).code;
  const realError = console.error;
  console.error = (...a) => errors.push(a.map(String).join(" ").slice(0, 300));
  try {
    const Mount = new Function("__h", "__mark", "useState", "useEffect", "useRef", "console", js)(
      h, __mark, useState, React.useEffect, React.useRef, { log: (...a) => log.push(a.map((x) => (typeof x === "string" ? x : show(x))).join(" ")) },
    );
    document.body.appendChild(host);
    const root = createRoot(host, { onUncaughtError: (e) => errors.push(String(e)) });
    root.render(h(Mount, null));
    await settle();
    snap("end");

    const frames = [];
    let seen = new Map();
    let pos = 0;
    const keep = (raw) => {
      const f = structuredClone({ ...raw.frame, queue: raw.frame.queue.map(({ slot, fn, next, ...q }) => q) });
      for (const c of f.comps) { const t = c.times; c.times = t - (seen.get(c.id) ?? 0); seen.set(c.id, t); }
      // 그림에 안 쓰는 칸은 비워서 파일을 줄여요. 화면과 탭 제목은 늘 남겨요.
      for (const panel of ["vars", "queue", "comps"]) if (!scene.view.includes(panel)) f[panel] = [];
      frames.push(f);
    };
    keep(tape.at(-1));
    pos = tape.length;
    for (const [n, step] of [...scene.steps, ...(scene.again ? [scene.again] : [])].entries()) {
      const todo = actionsOf(step, set);
      if (todo.length) {
        queue = [];
        used = {};
        snap("event");
        for (const a of todo) {
          if ("click" in a) {
            const card = a.in ? all(host, (e) => e.childNodes.some((c) => c.nodeType === 3) && e.nodeName !== "BUTTON" && e.textContent.includes(a.in))[0] : host;
            const b = card && all(card, (e) => e.nodeName === "BUTTON" && e.textContent === a.click)[0];
            if (!b) throw new Error(`${n + 1}단계: ${a.in ?? ""} ${a.click} 버튼이 화면에 없어요.`);
            click(b);
          } else type(all(host, (e) => e.nodeName === "INPUT")[0], a.type);
          await settle();
        }
        queue = queue.filter((q) => q.to === undefined);
        snap("end");
      }
      // 한 번에 여러 컴포넌트가 화면에 놓이면 commit이 여러 번 찍혀요. 이어진 것 중 마지막을 써요.
      let k = tape.findIndex((t, i) => i >= pos && t.tag === step.at);
      if (k < 0) throw new Error(`${n + 1}단계의 at ${step.at}에 닿지 않았어요. 지나간 순간: ${tape.slice(pos).map((t) => t.tag).join(", ")}`);
      while (step.at === "commit" && tape[k + 1]?.tag === "commit") k++;
      keep(tape[k]);
      pos = k + 1;
    }
    root.unmount();
    await settle();
    document.body.removeChild(host);
    if (errors.length) throw new Error("React가 오류나 경고를 냈어요 → " + errors[0]);
    return frames;
  } finally {
    console.error = realError;
  }
}

/** 장면 하나를 모든 조건으로 돌려요. */
export async function record(scene) {
  const out = {};
  const key = (set) => scene.knobs.map((k) => set[k.id]).join("|");
  for (const c of scene.cases) out[key(c.set)] = await recordCase(scene, c.set);
  return out;
}
