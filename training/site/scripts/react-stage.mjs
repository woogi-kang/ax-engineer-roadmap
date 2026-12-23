// React 장면의 무대예요. 화면 읽기, 버튼 찾기, 가짜 시계와 가짜 fetch를 두어요.
// react-tape.mjs가 써요. 지원하지 않는 것은 비슷하게 흉내 내지 않고 오류로 멈춰요.

const INLINE = new Set(["A", "B", "CODE", "EM", "I", "KBD", "LABEL", "MARK", "S", "SMALL", "SPAN", "STRONG", "SUB", "SUP", "U"]);
const NOT_YET = new Set(["SELECT", "TEXTAREA", "FORM", "IFRAME", "DETAILS", "DIALOG", "VIDEO", "CANVAS"]);
const kidsOf = (n) => [...n.childNodes];
const isInline = (el) => INLINE.has(el.nodeName) && kidsOf(el).every((c) => c.nodeType !== 1 || isInline(c));

/** 요소 아래에서 test에 맞는 것을 문서 순서로 모아요. */
export function under(root, test) {
  const out = [];
  const walk = (n) => { if (n.nodeType === 1 && test(n)) out.push(n); kidsOf(n).forEach(walk); };
  walk(root);
  return out;
}

/** 화면을 위에서부터 글자 줄, 입력창, 버튼으로 읽어요. strong이나 span처럼 줄 안에 있는 요소는 한 줄로 이어요. */
export function rowsOf(host) {
  const out = [];
  const walk = (el) => {
    if (NOT_YET.has(el.nodeName)) throw new Error(`<${el.nodeName.toLowerCase()}>은 아직 장면에서 쓸 수 없어요.`);
    if (el.nodeName === "BUTTON") return void out.push({ el, part: 0, kind: "button", text: el.textContent });
    if (el.nodeName === "INPUT") {
      if (!["text", "search"].includes(el.type)) throw new Error(`<input type="${el.type}">은 아직 장면에서 쓸 수 없어요.`);
      return void out.push({ el, part: 0, kind: "input", text: el.value, ...(!el.value && el.getAttribute("placeholder") ? { hint: el.getAttribute("placeholder") } : {}) });
    }
    let line = "";
    let part = 0;
    let wasInline = false;
    const flush = () => { const text = line.replace(/\s+/g, " ").trim(); if (text) out.push({ el, part: part++, kind: "text", text }); line = ""; };
    for (const c of kidsOf(el)) {
      if (c.nodeType === 3) { line += c.nodeValue; wasInline = false; } else if (c.nodeType === 1 && isInline(c)) { line += (wasInline ? " " : "") + c.textContent; wasInline = true; } else if (c.nodeType === 1) { flush(); if (c.nodeName !== "BR") walk(c); wasInline = false; }
    }
    flush();
  };
  walk(host);
  return out;
}

const words = (el) => {
  const out = [];
  const walk = (n) => { if (n.nodeType === 3) out.push(n.nodeValue.trim()); else if (n.nodeName !== "BUTTON") kidsOf(n).forEach(walk); };
  walk(el);
  return out;
};

/** 버튼 하나를 찾아요. where를 주면 그 글자가 적힌 카드의 버튼만 봐요. 하나로 정해지지 않으면 멈춰요. */
export function findButton(host, label, where) {
  const every = under(host, (e) => e.nodeName === "BUTTON");
  const same = every.filter((b) => b.textContent === label);
  const inCard = (b) => {
    // 같은 버튼이 하나뿐인 가장 넓은 상자까지가 그 카드예요.
    for (let p = b.parentNode; ; p = p.parentNode) {
      if (under(p, (e) => e.nodeName === "BUTTON" && e.textContent === label).length > 1) return false;
      if (words(p).includes(where)) return true;
      if (p === host) return false;
    }
  };
  const hit = where === undefined ? same : same.filter(inCard);
  if (hit.length === 1) return hit[0];
  const name = `${where === undefined ? "" : where + "의 "}'${label}' 버튼`;
  if (!hit.length && same.length) throw new Error(`'${label}' 버튼이 있는 카드에 ${where}라는 글자가 없어요. in에는 카드에 보이는 글자를 그대로 적으세요.`);
  if (!hit.length) throw new Error(`${name}이 화면에 없어요. 지금 있는 버튼: ${every.map((b) => b.textContent).join(", ") || "없음"}`);
  throw new Error(`${name}이 ${hit.length}개예요. in에 그 카드에 적힌 글자를 적으세요.`);
}

/** 글자를 치는 칸을 찾아요. 둘 이상이면 in에 placeholder를 적어요. */
export function findInput(host, where) {
  const every = under(host, (e) => e.nodeName === "INPUT");
  const hit = where === undefined ? every : every.filter((e) => e.getAttribute("placeholder") === where);
  if (hit.length !== 1) throw new Error(`${where ?? "글자를 칠"} 입력창이 ${hit.length}개예요. 하나로 정해지게 in에 placeholder를 적으세요.`);
  return hit[0];
}

/** 장면 코드에만 주는 시계예요. {wait: 1000}으로 보낸 만큼만 가서, 몇 번을 돌려도 결과가 같아요. */
export function makeClock() {
  let now = 0;
  let seq = 0;
  let fired = 0;
  const jobs = new Map();
  const add = (every) => (f, ms = 0, ...args) => { const wait = Math.max(every ? 1 : 0, Number(ms) || 0); jobs.set(++seq, { at: now + wait, every: every ? wait : 0, f, args }); return seq; };
  const drop = (id) => { jobs.delete(id); };
  return {
    api: { setTimeout: add(false), setInterval: add(true), clearTimeout: drop, clearInterval: drop },
    /** ms만큼 보내요. 타이머가 하나 울릴 때마다 after로 화면이 다 바뀌기를 기다려요. */
    async advance(ms, after) {
      const to = now + ms;
      for (;;) {
        const [id, job] = [...jobs].filter(([, j]) => j.at <= to).sort((a, b) => a[1].at - b[1].at || a[0] - b[0])[0] ?? [];
        if (!job) break;
        if (++fired > 2000) throw new Error("타이머가 2000번 넘게 울렸어요. 끝나지 않는 코드인지 보세요.");
        now = job.at;
        if (job.every) job.at += job.every; else jobs.delete(id);
        job.f(...job.args);
        await after();
      }
      now = to;
    },
  };
}

/** 장면의 fetch 표({주소: {json, status, wait, fail}})로 답하는 가짜 fetch예요. 표에 없는 주소는 complain으로 알려요. */
export function makeFetch(table, clock, complain) {
  return (url, options) => {
    const r = table?.[url];
    if (!r) complain(`fetch("${url}")에 줄 가짜 응답이 없어요. 장면의 fetch에 적으세요.`);
    if (options) complain("fetch의 두 번째 칸은 아직 장면에서 쓸 수 없어요.");
    return new Promise((ok, no) => {
      const answer = () => {
        if (!r || r.fail) return no(new TypeError("Failed to fetch"));
        const status = r.status ?? 200;
        ok({ ok: status < 400, status, json: async () => structuredClone(r.json) });
      };
      if (r?.wait) clock.api.setTimeout(answer, r.wait); else answer();
    });
  };
}

export function makeStorage(start = {}) {
  const box = new Map(Object.entries(start));
  return { getItem: (k) => box.get(String(k)) ?? null, setItem: (k, v) => void box.set(String(k), String(v)), removeItem: (k) => void box.delete(String(k)), clear: () => box.clear() };
}

/** 이름이 allow에 없으면 멈춰요. document나 window에서 되는 척하고 아무 일도 안 하는 일을 막아요. */
export function only(target, allow, name, complain) {
  const stop = (k) => { const m = `${name}.${String(k)}은 아직 장면에서 쓸 수 없어요.`; complain(m); throw new Error(m); };
  return new Proxy(target, {
    get: (t, k) => (allow.includes(k) ? t[k] : stop(k)),
    set: (t, k, v) => { if (!allow.includes(k)) stop(k); t[k] = v; return true; },
  });
}

/** 장면 코드가 쓸 수 있는 이름과 값이에요. 여기 없는 이름을 쓰면 "is not defined"로 멈춰요. */
export function sceneWorld({ React, document, scene, clock, log, complain, show }) {
  const say = (...a) => void log.push(a.map((x) => (typeof x === "string" ? x : x instanceof Error ? String(x) : show(x))).join(" "));
  const localStorage = makeStorage(scene.storage);
  const doc = only(document, ["title"], "document", complain);
  const fetch = makeFetch(scene.fetch, clock, complain);
  const hooks = Object.fromEntries(["useEffect", "useRef", "useMemo", "useCallback", "useContext", "createContext", "useReducer", "useId"].map((n) => [n, React[n]]));
  return {
    ...hooks, __Fragment: React.Fragment, Fragment: React.Fragment, ...clock.api, fetch, localStorage, document: doc,
    window: only({ ...clock.api, fetch, localStorage, document: doc }, ["setTimeout", "setInterval", "clearTimeout", "clearInterval", "fetch", "localStorage", "document"], "window", complain),
    console: { log: say, info: say, warn: say, error: say },
  };
}

/** 값을 화면에 적는 모양. 배열과 객체 안의 값도 같은 모양으로 적어요. */
export function show(v) {
  if (typeof v === "function") return "함수";
  if (typeof v === "string") return `"${v}"`;
  if (Array.isArray(v)) return `[${v.map(show).join(", ")}]`;
  if (v && Object.getPrototypeOf(v) === Object.prototype) return Object.keys(v).length ? `{ ${Object.entries(v).map(([k, x]) => `${k}: ${show(x)}`).join(", ")} }` : "{}";
  return String(v);
}
