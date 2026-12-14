// 직접 해 보기의 터미널 장면이 쓰는 작은 셸 흉내예요. cd, ls, pwd, mkdir, touch, mv, cp, rm만 알아요.
// 교안 데이터에는 시작 폴더와 명령만 적고, 화면과 검사 스크립트가 모두 이 함수로 결과를 계산해요.
// 검사 스크립트(node)가 그대로 불러 쓰도록 타입을 지우면 바로 도는 문법만 써요.

/** 폴더는 객체, 파일은 null이에요. 맨 위가 홈(~)이에요. */
export type Tree = { [name: string]: Tree | null };
export type TermStart = { cwd: string; tree: Tree };
export type TermState = { cwd: string[]; tree: Tree };
export type TermStep = { state: TermState; out: string; added: string[]; removed: string[] };
export type TermExpect = { count?: string[]; where?: string; cwd?: boolean };

const HOME = "/home/me";

function clone(tree: Tree): Tree {
  return JSON.parse(JSON.stringify(tree));
}

export function startState(start: TermStart): TermState {
  return { cwd: start.cwd ? start.cwd.split("/") : [], tree: clone(start.tree) };
}

function resolve(cwd: string[], target: string): string[] {
  const parts = target.startsWith("~") ? [] : [...cwd];
  for (const seg of target.replace(/^~\/?/, "").split("/")) {
    if (!seg || seg === ".") continue;
    if (seg === "..") parts.pop();
    else parts.push(seg);
  }
  return parts;
}

function find(tree: Tree, parts: string[]): Tree | null | undefined {
  let node: Tree | null | undefined = tree;
  for (const seg of parts) {
    if (!node || !Object.hasOwn(node, seg)) return undefined;
    node = node[seg];
  }
  return node;
}

/** 모든 항목의 경로. 폴더는 끝에 /를 붙여요. */
export function paths(tree: Tree, base = ""): string[] {
  const list: string[] = [];
  for (const [name, node] of Object.entries(tree)) {
    const here = base + name;
    if (node) list.push(here + "/", ...paths(node, here + "/"));
    else list.push(here);
  }
  return list;
}

export function prompt(cwd: string[]): string {
  return "~" + cwd.map((seg) => "/" + seg).join("");
}

function place(state: TermState, args: string[], name: "mv" | "cp", recursive: boolean): string {
  const [from, to] = args;
  if (!from || !to) return `${name}: missing file operand`;
  const src = resolve(state.cwd, from);
  const node = find(state.tree, src);
  if (node === undefined || !src.length) return `${name}: cannot stat '${from}': No such file or directory`;
  if (name === "cp" && node && !recursive) return `cp: -r not specified; omitting directory '${from}'`;
  let dest = resolve(state.cwd, to);
  const there = find(state.tree, dest);
  if (there) dest = [...dest, src[src.length - 1]];
  else if (there === null && node) return `${name}: cannot overwrite non-directory '${to}' with directory '${from}'`;
  const parent = find(state.tree, dest.slice(0, -1));
  if (!parent) return `${name}: cannot ${name === "mv" ? "move" : "create regular file"} '${to}': No such file or directory`;
  if (name === "mv" && dest.join("/").startsWith(src.join("/") + "/")) return `mv: cannot move '${from}' to a subdirectory of itself`;
  const copy = node ? clone(node) : null;
  if (name === "mv") delete (find(state.tree, src.slice(0, -1)) as Tree)[src[src.length - 1]];
  parent[dest[dest.length - 1]] = copy;
  return "";
}

/** 명령 한 줄을 실행해요. state는 그대로 두고 새 상태를 돌려줘요. */
export function run(before: TermState, line: string): TermStep {
  const state: TermState = { cwd: [...before.cwd], tree: clone(before.tree) };
  const [cmd, ...rest] = line.trim().split(/\s+/);
  const flags = rest.filter((a) => a.startsWith("-")).join("");
  const args = rest.filter((a) => !a.startsWith("-"));
  let out = "";
  if (cmd === "pwd") out = HOME + state.cwd.map((seg) => "/" + seg).join("");
  else if (cmd === "cd") {
    const target = resolve(state.cwd, args[0] ?? "~");
    const node = find(state.tree, target);
    if (node === undefined) out = `bash: cd: ${args[0]}: No such file or directory`;
    else if (node === null) out = `bash: cd: ${args[0]}: Not a directory`;
    else state.cwd = target;
  } else if (cmd === "ls") {
    const target = args[0] ?? ".";
    const node = find(state.tree, resolve(state.cwd, target));
    if (node === undefined) out = `ls: cannot access '${target}': No such file or directory`;
    else out = node ? Object.keys(node).sort().join("  ") : target;
  } else if (cmd === "mkdir" || cmd === "touch") {
    for (const arg of args) {
      const target = resolve(state.cwd, arg);
      const parent = find(state.tree, target.slice(0, -1));
      const name = target[target.length - 1];
      if (!parent) out = `${cmd}: cannot ${cmd === "mkdir" ? "create directory" : "touch"} '${arg}': No such file or directory`;
      else if (cmd === "touch") parent[name] ??= null;
      else if (Object.hasOwn(parent, name)) out = flags.includes("p") ? "" : `mkdir: cannot create directory '${arg}': File exists`;
      else parent[name] = {};
    }
  } else if (cmd === "mv" || cmd === "cp") out = place(state, args, cmd, /r/i.test(flags));
  else if (cmd === "rm") {
    for (const arg of args) {
      const target = resolve(state.cwd, arg);
      const node = find(state.tree, target);
      if (node === undefined || !target.length) out = `rm: cannot remove '${arg}': No such file or directory`;
      else if (node && !flags.includes("r")) out = `rm: cannot remove '${arg}': Is a directory`;
      else delete (find(state.tree, target.slice(0, -1)) as Tree)[target[target.length - 1]];
    }
  } else out = `bash: ${cmd}: command not found`;
  const old = new Set(paths(before.tree));
  const now = new Set(paths(state.tree));
  return {
    state,
    out,
    added: [...now].filter((p) => !old.has(p)),
    removed: [...old].filter((p) => !now.has(p)),
  };
}

/** 시작 상태에 명령을 차례로 실행해 단계마다 결과를 모아요. 0번은 시작 화면이에요. */
export function runAll(start: TermStart, lines: string[]): TermStep[] {
  const frames: TermStep[] = [{ state: startState(start), out: "", added: [], removed: [] }];
  for (const line of lines) frames.push(run(frames[frames.length - 1].state, line));
  return frames;
}

/** 예측 문제의 정답을 상태에서 계산해요. 교안 데이터의 answer와 같아야 검사를 통과해요. */
export function measure(state: TermState, expect: TermExpect): string {
  if (expect.count) {
    let n = 0;
    for (const dir of expect.count) {
      const node = find(state.tree, dir ? dir.split("/") : []);
      if (node) n += Object.values(node).filter((v) => v === null).length;
    }
    return n + "개";
  }
  if (expect.where) {
    const hit = paths(state.tree).find((p) => p === expect.where || p.endsWith("/" + expect.where));
    if (!hit) return "없음";
    const parts = hit.split("/");
    return parts.length > 1 ? parts[parts.length - 2] : "~";
  }
  if (expect.cwd) return state.cwd[state.cwd.length - 1] ?? "~";
  return "";
}
