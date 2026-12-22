// 장면 코드에 기록용 표시를 끼워요. 글자 찾기가 아니라 TSX 문법 트리로 자리를 찾아요(편집기에 쓰는 CodeMirror의 파서).
// 자리를 정하지 못하면 짐작하지 않고 까닭을 적은 오류로 멈춰요.
import { tsxLanguage } from "@codemirror/lang-javascript";
import { transform } from "sucrase";

const kids = (n) => { const out = []; for (let c = n.firstChild; c; c = c.nextSibling) out.push(c); return out; };
const find = (n, name) => kids(n).find((c) => c.name === name);
const isStatement = (n) => /(Statement|Declaration)$/.test(n.name);

/** 끼워 넣은 코드: __self(이 함수를 부른 컴포넌트), __vars(지금 값), __mark(줄에 닿음), __useState(state 이름), __at(set을 부른 글자) */
export function instrument({ setup = [], code, mount, read = [], stops = [] }) {
  const src = [...setup, ...code].join("\n");
  const starts = [0];
  for (let i = 0; i < src.length; i++) if (src[i] === "\n") starts.push(i + 1);
  const lineOf = (at) => { let k = starts.length - 1; while (starts[k] > at) k--; return k + 1 - setup.length; };
  const text = (n) => src.slice(n.from, n.to);
  const edits = [];
  const put = (from, to, s) => edits.push({ from, to, s, n: edits.length });
  const nodes = [];
  const walk = (n) => { nodes.push(n); kids(n).forEach(walk); };
  const top = tsxLanguage.parser.parse(src).topNode;
  walk(top);
  const broken = nodes.find((n) => n.type.isError);
  if (broken) throw new Error(`코드 ${lineOf(broken.from)}번 줄 근처의 문법을 읽지 못했어요.`);

  // import와 export는 파일을 나눌 때 쓰는 말이라 한 덩어리로 돌릴 때는 지워요.
  const decls = [];
  for (const n of kids(top)) {
    if (n.name === "ImportDeclaration") put(n.from, n.to, "");
    else if (n.name === "ExportDeclaration") {
      const inner = kids(n).find(isStatement);
      put(n.from, inner ? inner.from : n.to, "");
      if (inner) decls.push(inner);
    } else decls.push(n);
  }

  // 맨 바깥 함수: 컴포넌트와 직접 만든 hook
  const fns = [];
  for (const d of decls) {
    const holder = d.name === "FunctionDeclaration" ? d : d.name === "VariableDeclaration" ? kids(d).find((c) => c.name === "ArrowFunction" || c.name === "FunctionExpression") : null;
    const body = holder && find(holder, "Block");
    if (!body) continue;
    const name = text(find(d, "VariableDefinition"));
    fns.push({ name, body, params: find(holder, "ParamList") });
    put(body.from + 1, body.from + 1, ` const __me = __self(${JSON.stringify(name)});`);
  }

  // useState가 돌려주는 두 칸의 이름
  const setters = new Set();
  for (const n of nodes) {
    if (n.name !== "CallExpression") continue;
    const callee = n.firstChild.name === "InstantiationExpression" ? n.firstChild.firstChild : n.firstChild;
    if (callee.name !== "VariableName" || text(callee) !== "useState") continue;
    const pattern = n.parent.name === "VariableDeclaration" ? find(n.parent, "ArrayPattern") : null;
    const names = pattern ? kids(pattern).filter((c) => c.name === "VariableDefinition").map(text) : [];
    if (names.length !== 2) throw new Error(`${lineOf(n.from)}번 줄의 useState는 const [값, 바꾸는 함수] 모양으로 적어야 기록할 수 있어요.`);
    setters.add(names[1]);
    put(n.from, find(n, "ArgList").from, `__useState(${names.map((x) => JSON.stringify(x)).join(", ")})`);
  }
  for (const n of nodes) {
    if (n.name !== "CallExpression" || n.firstChild.name !== "VariableName" || !setters.has(text(n.firstChild))) continue;
    put(n.firstChild.from, n.firstChild.to, `__at(${JSON.stringify(text(n).replace(/\s+/g, " "))}, ${text(n.firstChild)})`);
  }

  // "지금 함수 안의 값"에 보일 이름은 한 함수 안에 있어야 해요. 마지막 이름을 만든 바로 뒤에서 읽어요.
  let owner = null;
  const thunks = `{ ${read.map((r) => `${JSON.stringify(r)}: () => ${r}`).join(", ")} }`;
  if (read.length) {
    const roots = [...new Set(read.map((r) => r.match(/^[\p{L}_$][\p{L}\p{N}_$]*/u)?.[0] ?? r))];
    const made = (f) => {
      const at = new Map();
      if (f.params) for (const n of nodes) if (n.name === "VariableDefinition" && n.from >= f.params.from && n.to <= f.params.to) at.set(text(n), f.body.from + 1);
      for (const s of kids(f.body).filter(isStatement)) for (const n of nodes) {
        if (n.name !== "VariableDefinition" || n.from < s.from || n.to > s.to) continue;
        const direct = s.name === "FunctionDeclaration" ? n.from === find(s, "VariableDefinition").from : s.name === "VariableDeclaration" && n.to <= (find(s, "Equals")?.from ?? s.to);
        if (direct) at.set(text(n), s.to);
      }
      return at;
    };
    const maps = fns.map((f) => ({ f, at: made(f) }));
    for (const r of roots) if (!maps.some((m) => m.at.has(r))) throw new Error(`read의 ${r}을 만드는 곳이 코드에 없어요.`);
    const all = maps.filter((m) => roots.every((r) => m.at.has(r)));
    if (!all.length) throw new Error(`read의 이름(${roots.join(", ")})은 한 함수 안에 있어야 해요.`);
    const named = all.filter((m) => /^[A-Z]/.test(m.f.name));
    const pick = named.length ? named : all;
    if (pick.length > 1) throw new Error(`read의 ${roots.join(", ")}이 ${pick.map((m) => m.f.name).join(", ")}에 모두 있어서 어느 쪽인지 정할 수 없어요.`);
    owner = pick[0].f;
    const last = Math.max(...roots.map((r) => pick[0].at.get(r)));
    put(last, last, ` __vars(__me, ${thunks});`);
  }

  // 멈출 줄: 그 줄에서 시작하는 문장이 끝난 바로 뒤
  for (const line of new Set(stops)) {
    if (!Number.isInteger(line) || line < 1 || line > code.length) throw new Error(`at ${line}: 코드는 1~${code.length}번 줄까지예요.`);
    const here = nodes.filter((n) => isStatement(n) && lineOf(n.from) === line);
    const outer = here.filter((n) => !here.some((o) => o !== n && o.from <= n.from && o.to >= n.to));
    const s = outer.at(-1);
    if (!s || !/^(VariableDeclaration|ExpressionStatement|IfStatement|ForStatement|WhileStatement)$/.test(s.name)) throw new Error(`${line}번 줄에는 멈출 수 있는 문장이 없어요 → ${code[line - 1].trim() || "빈 줄"}`);
    const fn = fns.find((f) => s.from >= f.body.from && s.to <= f.body.to);
    const call = ` __mark(${line}, ${fn ? "__me" : "null"}, ${fn && fn === owner ? thunks : "null"});`;
    if (["Block", "Script"].includes(s.parent.name)) put(s.to, s.to, call);
    else { put(s.from, s.from, "{ "); put(s.to, s.to, call + " }"); } // 중괄호 없는 if의 다음 줄
  }

  let out = src;
  // 뒤에서부터 고쳐요. 같은 자리면 바꾸기를 먼저 하고, 끼우기는 나중에 적은 것부터 해서 적은 순서대로 남겨요.
  const swaps = (e) => Number(e.to > e.from);
  for (const e of edits.sort((a, b) => b.from - a.from || swaps(b) - swaps(a) || b.n - a.n)) out = out.slice(0, e.from) + e.s + out.slice(e.to);
  // 블록으로 감싸서, setup에서 fetch 같은 이름을 새로 만들어도 부딪치지 않게 해요.
  return transform(`{\n${out}\nreturn ${mount};\n}`, { transforms: ["typescript", "jsx"], jsxRuntime: "classic", jsxPragma: "__h", jsxFragmentPragma: "__Fragment", production: true }).code;
}
