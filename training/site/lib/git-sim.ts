// 직접 해 보기의 Git 장면이 쓰는 작은 Git 흉내예요.
// 파일 내용은 한 파일에 글자 하나(여러 줄도 돼요)로 다루고, 커밋 번호는 부모·파일·메시지로 계산한 짧은 해시예요.
// 그래서 같은 수정을 다른 부모 위에 다시 만들면(rebase) 번호가 바뀌고, 그대로 두면 번호도 그대로예요.
// 화면과 검사 스크립트(scripts/check-try.mjs)가 같은 함수로 결과를 계산해요. node가 바로 읽도록 타입을 지우면 도는 문법만 써요.

export type Files = { [name: string]: string };
export type GitCommitIn = { id: string; msg: string; parents?: string[]; files: Files };
export type GitPr = { n: number; title: string; head: string; base: string; state?: "OPEN" | "MERGED" | "CLOSED" };
export type GitStart = {
  /** 저장소 폴더 이름(프롬프트에 보여요). */
  repo?: string;
  /** 오래된 것부터. id는 데이터 안에서만 쓰는 이름이고 화면에는 계산한 해시가 보여요. */
  commits: GitCommitIn[];
  branches: { [name: string]: string };
  head: string;
  /** 없으면 HEAD 커밋과 같아요. */
  work?: Files;
  index?: Files;
  /** GitHub(원격 origin)의 브랜치 */
  remote?: { [name: string]: string };
  /** 내 컴퓨터가 마지막으로 받아 둔 원격 위치(origin/main 등). 없으면 remote와 같아요. */
  tracking?: { [name: string]: string };
  prs?: GitPr[];
};
export type Commit = { hash: string; msg: string; parents: string[]; files: Files };
export type GitState = {
  repo: string;
  commits: { [hash: string]: Commit };
  branches: { [name: string]: string };
  head: string;
  work: Files;
  index: Files;
  remote: { [name: string]: string } | null;
  tracking: { [name: string]: string };
  stash: { msg: string; work: Files; index: Files }[];
  merging: { theirs: string; name: string; files: string[] } | null;
  prs: GitPr[];
};
export type GitResult = "ok" | "noop" | "rejected" | "conflict" | "error";
export type GitStep = { state: GitState; out: string; result: GitResult };
export type GitExpect = {
  /** 파일 내용: work(작업 폴더), index(대기실), head(마지막 커밋), 브랜치 이름, origin/이름, github/이름 */
  file?: string;
  in?: string;
  /** 브랜치 끝 커밋의 메시지: main, origin/main, github/main */
  tip?: string;
  /** 현재 브랜치 이름 */
  head?: boolean;
  /** 이 명령의 결과: ok, noop, rejected, conflict, error */
  result?: boolean;
  /** 메시지가 이것인 커밋의 해시가 처음과 같은지: same, new */
  hash?: string;
  /** PR의 칸: base, head, state */
  pr?: number;
  field?: "base" | "head" | "state";
  /** 이 브랜치에서 닿는 커밋 수 */
  count?: string;
  /** 메시지가 이것인 커밋의 부모 수 */
  parents?: string;
  /** 출력에서 이 글자로 시작하는 첫 줄(diff의 + 나 -), 앞 글자는 떼요 */
  outLine?: string;
  /** 계산한 값을 화면 글자로 바꿔요. */
  map?: { [raw: string]: string };
};

const clone = <T,>(v: T): T => JSON.parse(JSON.stringify(v));
const sortFiles = (f: Files): Files => Object.fromEntries(Object.keys(f).sort().map((k) => [k, f[k]]));
const same = (a: Files, b: Files) => JSON.stringify(sortFiles(a)) === JSON.stringify(sortFiles(b));

/** 커밋 번호. 부모, 파일, 메시지가 같으면 같은 번호예요. */
export function hashOf(parents: string[], files: Files, msg: string): string {
  const text = JSON.stringify([parents, sortFiles(files), msg]);
  let h1 = 0x811c9dc5;
  let h2 = 0x01000193;
  for (let i = 0; i < text.length; i++) {
    const c = text.charCodeAt(i);
    h1 = Math.imul(h1 ^ c, 0x01000193) >>> 0;
    h2 = Math.imul(h2 ^ (c + i), 0x5bd1e995) >>> 0;
  }
  return ((h1 ^ (h2 >>> 7)) >>> 0).toString(16).padStart(8, "0").slice(0, 7);
}

export function startGit(start: GitStart): GitState {
  const commits: GitState["commits"] = {};
  const ids: { [id: string]: string } = {};
  for (const c of start.commits) {
    const parents = (c.parents ?? []).map((p) => ids[p]);
    const hash = hashOf(parents, c.files, c.msg);
    ids[c.id] = hash;
    commits[hash] = { hash, msg: c.msg, parents, files: clone(c.files) };
  }
  const refs = (m?: { [k: string]: string }) => Object.fromEntries(Object.entries(m ?? {}).map(([k, v]) => [k, ids[v]]));
  const branches = refs(start.branches);
  const tip = branches[start.head];
  const files = tip ? commits[tip].files : {};
  const remote = start.remote ? refs(start.remote) : null;
  const tracking = start.tracking
    ? refs(start.tracking)
    : Object.fromEntries(Object.entries(remote ?? {}).map(([k, v]) => ["origin/" + k, v]));
  return {
    repo: start.repo ?? "cafe",
    commits,
    branches,
    head: start.head,
    work: clone(start.work ?? files),
    index: clone(start.index ?? files),
    remote,
    tracking,
    stash: [],
    merging: null,
    prs: clone(start.prs ?? []).map((p) => ({ ...p, state: p.state ?? "OPEN" })),
  };
}

/** 따옴표를 지키며 나눠요. */
function words(line: string): string[] {
  const out: string[] = [];
  const re = /"([^"]*)"|'([^']*)'|(\S+)/g;
  let m;
  while ((m = re.exec(line))) out.push(m[1] ?? m[2] ?? m[3]);
  return out;
}

export const tipOf = (s: GitState) => s.branches[s.head] ?? null;
const headFiles = (s: GitState): Files => {
  const t = tipOf(s);
  return t ? s.commits[t].files : {};
};

/** 이름을 커밋 번호로: 브랜치, origin/이름, HEAD, 해시 */
function resolve(s: GitState, name: string): string | null {
  if (name === "HEAD") return tipOf(s);
  if (Object.hasOwn(s.branches, name)) return s.branches[name];
  if (Object.hasOwn(s.tracking, name)) return s.tracking[name];
  const hit = Object.keys(s.commits).filter((h) => h.startsWith(name));
  return hit.length === 1 ? hit[0] : null;
}

function ancestors(s: GitState, from: string | null): Set<string> {
  const seen = new Set<string>();
  const todo = from ? [from] : [];
  while (todo.length) {
    const h = todo.pop() as string;
    if (seen.has(h)) continue;
    seen.add(h);
    todo.push(...s.commits[h].parents);
  }
  return seen;
}
const isAncestor = (s: GitState, a: string | null, b: string | null) => !a || (!!b && ancestors(s, b).has(a));

function mergeBase(s: GitState, a: string, b: string): string | null {
  const mine = ancestors(s, a);
  // b 쪽에서 가까운 순서로 찾아요.
  const queue = [b];
  const seen = new Set<string>();
  while (queue.length) {
    const h = queue.shift() as string;
    if (seen.has(h)) continue;
    seen.add(h);
    if (mine.has(h)) return h;
    queue.push(...s.commits[h].parents);
  }
  return null;
}

/** 이 상태가 아는 모든 커밋(브랜치, 원격, 받아 둔 원격, stash에서 닿는 것) */
export function reachable(s: GitState): Set<string> {
  const all = new Set<string>();
  const roots = [...Object.values(s.branches), ...Object.values(s.tracking), ...Object.values(s.remote ?? {})];
  if (s.merging) roots.push(s.merging.theirs);
  for (const r of roots) for (const h of ancestors(s, r)) all.add(h);
  return all;
}

function newCommit(s: GitState, parents: string[], files: Files, msg: string): string {
  const hash = hashOf(parents, files, msg);
  s.commits[hash] = { hash, msg, parents, files: clone(files) };
  return hash;
}

/** 세 갈래 합치기. 같은 파일을 양쪽이 다르게 고쳤으면 충돌 표시를 넣어요. */
function threeWay(base: Files, ours: Files, theirs: Files, label: string) {
  const names = [...new Set([...Object.keys(base), ...Object.keys(ours), ...Object.keys(theirs)])].sort();
  const files: Files = {};
  const conflicts: string[] = [];
  for (const f of names) {
    const b = base[f];
    const o = ours[f];
    const t = theirs[f];
    let v: string | undefined;
    if (o === t) v = o;
    else if (o === b) v = t;
    else if (t === b) v = o;
    else {
      conflicts.push(f);
      v = `<<<<<<< HEAD\n${o ?? ""}\n=======\n${t ?? ""}\n>>>>>>> ${label}`;
    }
    if (v !== undefined) files[f] = v;
  }
  return { files, conflicts };
}

function short(s: GitState, h: string | null) {
  return h ? h : "0000000";
}

/** 작업 폴더나 대기실에 커밋하지 않은 변경이 있는지 */
function dirty(s: GitState) {
  return !same(s.work, headFiles(s)) || !same(s.index, headFiles(s));
}

function moveTo(s: GitState, target: string) {
  const files = s.commits[target].files;
  s.work = clone(files);
  s.index = clone(files);
}

function doMerge(s: GitState, name: string, flags: string[]): GitStep {
  const theirs = resolve(s, name);
  if (!theirs) return { state: s, out: `merge: ${name} - not something we can merge`, result: "error" };
  const ours = tipOf(s);
  if (isAncestor(s, theirs, ours)) return { state: s, out: "Already up to date.", result: "noop" };
  if (ours && isAncestor(s, ours, theirs) && !flags.includes("--no-ff")) {
    if (dirty(s)) return { state: s, out: "error: Your local changes would be overwritten by merge.", result: "error" };
    s.branches[s.head] = theirs;
    moveTo(s, theirs);
    return { state: s, out: `Updating ${short(s, ours)}..${theirs}\nFast-forward`, result: "ok" };
  }
  if (flags.includes("--ff-only")) return { state: s, out: "fatal: Not possible to fast-forward, aborting.", result: "error" };
  if (dirty(s)) return { state: s, out: "error: Your local changes would be overwritten by merge.", result: "error" };
  const base = ours ? mergeBase(s, ours, theirs) : null;
  const { files, conflicts } = threeWay(base ? s.commits[base].files : {}, headFiles(s), s.commits[theirs].files, name);
  if (conflicts.length) {
    s.work = files;
    s.index = { ...headFiles(s) };
    s.merging = { theirs, name, files: conflicts };
    return {
      state: s,
      out: conflicts.map((f) => `CONFLICT (content): Merge conflict in ${f}`).join("\n") + "\nAutomatic merge failed; fix conflicts and then commit the result.",
      result: "conflict",
    };
  }
  const msg = `Merge branch '${name}'`;
  const hash = newCommit(s, ours ? [ours, theirs] : [theirs], files, msg);
  s.branches[s.head] = hash;
  moveTo(s, hash);
  return { state: s, out: "Merge made by the 'ort' strategy.", result: "ok" };
}

function fetch(s: GitState): string {
  if (!s.remote) return "fatal: 'origin' does not appear to be a git repository";
  const lines: string[] = [];
  for (const [b, h] of Object.entries(s.remote)) {
    const old = s.tracking["origin/" + b];
    if (old !== h) lines.push(old ? `   ${old}..${h}  ${b} -> origin/${b}` : ` * [new branch]      ${b} -> origin/${b}`);
    s.tracking["origin/" + b] = h;
  }
  return lines.length ? "From https://github.com/team/" + s.repo + "\n" + lines.join("\n") : "";
}

function diffText(a: Files, b: Files): string {
  const names = [...new Set([...Object.keys(a), ...Object.keys(b)])].sort();
  const out: string[] = [];
  for (const f of names) {
    if (a[f] === b[f]) continue;
    out.push(`--- a/${f}`, `+++ b/${f}`);
    if (a[f] !== undefined) out.push(...a[f].split("\n").map((l) => "-" + l));
    if (b[f] !== undefined) out.push(...b[f].split("\n").map((l) => "+" + l));
  }
  return out.join("\n");
}

function git(s: GitState, args: string[]): GitStep {
  const [sub, ...rest] = args;
  const flags = rest.filter((a) => a.startsWith("-"));
  const plain = rest.filter((a) => !a.startsWith("-"));
  const ok = (out = ""): GitStep => ({ state: s, out, result: "ok" });
  const err = (out: string): GitStep => ({ state: s, out, result: "error" });

  if (sub === "add") {
    const targets = plain.includes(".") ? [...new Set([...Object.keys(s.work), ...Object.keys(s.index)])] : plain;
    for (const f of targets) {
      if (Object.hasOwn(s.work, f)) s.index[f] = s.work[f];
      else if (Object.hasOwn(s.index, f)) delete s.index[f];
      else return err(`fatal: pathspec '${f}' did not match any files`);
      if (s.merging) s.merging.files = s.merging.files.filter((x) => x !== f);
    }
    return ok();
  }
  if (sub === "rm") {
    for (const f of plain) {
      if (!Object.hasOwn(s.index, f)) return err(`fatal: pathspec '${f}' did not match any files`);
      delete s.index[f];
      if (!flags.includes("--cached")) delete s.work[f];
    }
    return ok(plain.map((f) => `rm '${f}'`).join("\n"));
  }
  if (sub === "commit") {
    const at = rest.indexOf("-m");
    const msg = at >= 0 ? rest[at + 1] : s.merging ? `Merge branch '${s.merging.name}'` : "";
    if (!msg) return err("Aborting commit due to empty commit message.");
    const tip = tipOf(s);
    if (s.merging) {
      if (s.merging.files.length) return err("error: Committing is not possible because you have unmerged files.");
      const hash = newCommit(s, [tip as string, s.merging.theirs], s.index, msg);
      s.branches[s.head] = hash;
      s.merging = null;
      return ok(`[${s.head} ${hash}] ${msg}`);
    }
    if (same(s.index, headFiles(s))) {
      const out = same(s.work, s.index) ? "nothing to commit, working tree clean" : 'no changes added to commit (use "git add" and/or "git commit -a")';
      return { state: s, out, result: "noop" };
    }
    const hash = newCommit(s, tip ? [tip] : [], s.index, msg);
    s.branches[s.head] = hash;
    return ok(`[${s.head} ${hash}] ${msg}`);
  }
  if (sub === "branch") {
    if (!plain.length) return ok(Object.keys(s.branches).sort().map((b) => (b === s.head ? "* " : "  ") + b).join("\n"));
    const [name, from] = plain;
    if (Object.hasOwn(s.branches, name)) return err(`fatal: a branch named '${name}' already exists`);
    const at = from ? resolve(s, from) : tipOf(s);
    if (!at) return err(`fatal: not a valid object name: '${from ?? "HEAD"}'`);
    s.branches[name] = at;
    return ok();
  }
  if (sub === "switch" || sub === "checkout") {
    const create = flags.includes("-c") || flags.includes("-b");
    const name = plain[0];
    if (create) {
      if (Object.hasOwn(s.branches, name)) return err(`fatal: a branch named '${name}' already exists`);
      s.branches[name] = tipOf(s) as string;
      s.head = name;
      return ok(`Switched to a new branch '${name}'`);
    }
    if (!Object.hasOwn(s.branches, name)) {
      const t = s.tracking["origin/" + name];
      if (!t) return err(`fatal: invalid reference: ${name}`);
      s.branches[name] = t;
    }
    if (name === s.head) return { state: s, out: `Already on '${name}'`, result: "noop" };
    const from = headFiles(s);
    const to = s.commits[s.branches[name]].files;
    const names = new Set([...Object.keys(from), ...Object.keys(to), ...Object.keys(s.work), ...Object.keys(s.index)]);
    for (const f of names) {
      const local = s.work[f] !== from[f] || s.index[f] !== from[f];
      if (local && to[f] !== from[f]) return err(`error: Your local changes to the following files would be overwritten by checkout:\n\t${f}`);
    }
    for (const f of names) {
      const local = s.work[f] !== from[f] || s.index[f] !== from[f];
      if (local) continue;
      if (to[f] === undefined) {
        delete s.work[f];
        delete s.index[f];
      } else {
        s.work[f] = to[f];
        s.index[f] = to[f];
      }
    }
    s.head = name;
    return ok(`Switched to branch '${name}'`);
  }
  if (sub === "merge") return doMerge(s, plain[0], flags);
  if (sub === "restore") {
    const staged = flags.includes("--staged") || flags.includes("-S");
    const src = rest.find((a) => a.startsWith("--source="))?.slice(9);
    const files = src ? s.commits[resolve(s, src) as string]?.files : staged ? headFiles(s) : s.index;
    if (!files) return err(`fatal: could not resolve ${src}`);
    for (const f of plain) {
      const into = staged ? s.index : s.work;
      if (Object.hasOwn(files, f)) into[f] = files[f];
      else if (staged || Object.hasOwn(s.index, f)) delete into[f];
      else return err(`error: pathspec '${f}' did not match any file(s) known to git`);
    }
    return ok();
  }
  if (sub === "stash") {
    const what = plain[0] ?? "push";
    if (what === "push" || what === "save") {
      if (!dirty(s)) return { state: s, out: "No local changes to save", result: "noop" };
      const tip = tipOf(s) as string;
      const msg = `WIP on ${s.head}: ${tip} ${s.commits[tip].msg}`;
      // 기록에 없는 새 파일은 stash에 들어가지 않고 작업 폴더에 남아요.
      const tracked = (f: string) => Object.hasOwn(s.index, f) || Object.hasOwn(headFiles(s), f);
      const work = Object.fromEntries(Object.entries(s.work).filter(([f]) => tracked(f)));
      s.stash.unshift({ msg, work, index: clone(s.index) });
      const head = headFiles(s);
      s.work = { ...Object.fromEntries(Object.entries(s.work).filter(([f]) => !tracked(f))), ...clone(head) };
      s.index = clone(head);
      return ok(`Saved working directory and index state ${msg}`);
    }
    if (what === "list") return ok(s.stash.map((e, i) => `stash@{${i}}: ${e.msg}`).join("\n"));
    if (what === "pop" || what === "apply") {
      const e = s.stash[0];
      if (!e) return err("error: No stash entries found.");
      const head = headFiles(s);
      for (const f of new Set([...Object.keys(e.work), ...Object.keys(head)])) {
        if (s.work[f] !== head[f]) return err(`error: Your local changes to the following files would be overwritten by merge:\n\t${f}`);
      }
      for (const f of Object.keys(e.work)) s.work[f] = e.work[f];
      for (const f of Object.keys(head)) if (!Object.hasOwn(e.work, f)) delete s.work[f];
      // --index 없이 꺼내면 대기실은 비우고(새로 만든 파일만 남기고) 작업 폴더로 돌려놔요.
      for (const f of Object.keys(e.index)) if (!Object.hasOwn(head, f)) s.index[f] = e.index[f];
      if (what === "pop") s.stash.shift();
      return ok(what === "pop" ? "Dropped refs/stash@{0}" : "");
    }
    return err(`error: unknown subcommand: ${what}`);
  }
  if (sub === "fetch") return ok(fetch(s));
  if (sub === "pull") {
    if (!s.remote) return err("fatal: 'origin' does not appear to be a git repository");
    const fetched = fetch(s);
    const branch = plain[1] ?? s.head;
    const target = "origin/" + branch;
    if (!s.tracking[target]) return err(`fatal: couldn't find remote ref ${branch}`);
    if (flags.includes("--rebase")) {
      const r = rebase(s, target);
      return { ...r, out: [fetched, r.out].filter(Boolean).join("\n") };
    }
    const r = doMerge(s, target, flags);
    return { ...r, out: [fetched, r.out].filter(Boolean).join("\n") };
  }
  if (sub === "push") {
    if (!s.remote) return err("fatal: No configured push destination.");
    const branch = plain[1] ?? s.head;
    const tip = s.branches[branch];
    const there = s.remote[branch] ?? null;
    if (there === tip) return { state: s, out: "Everything up-to-date", result: "noop" };
    if (there && !isAncestor(s, there, tip) && !flags.includes("--force") && !flags.includes("-f")) {
      return {
        state: s,
        out: ` ! [rejected]        ${branch} -> ${branch} (fetch first)\nerror: failed to push some refs to 'https://github.com/team/${s.repo}.git'`,
        result: "rejected",
      };
    }
    s.remote[branch] = tip;
    s.tracking["origin/" + branch] = tip;
    return ok(`To https://github.com/team/${s.repo}.git\n` + (there ? `   ${there}..${tip}  ${branch} -> ${branch}` : ` * [new branch]      ${branch} -> ${branch}`));
  }
  if (sub === "rebase") return rebase(s, plain[0]);
  if (sub === "log") {
    const list: string[] = [];
    const order = topo(s, [tipOf(s) as string]);
    for (const h of order) list.push(`${h} ${s.commits[h].msg}`);
    return ok(list.join("\n"));
  }
  if (sub === "status") {
    if (s.merging) return ok(`You have unmerged paths.\n\tboth modified:   ${s.merging.files.join(", ")}`);
    const head = headFiles(s);
    const staged = Object.keys({ ...head, ...s.index }).filter((f) => head[f] !== s.index[f]);
    const changed = Object.keys({ ...s.index, ...s.work }).filter((f) => s.index[f] !== s.work[f] && Object.hasOwn(s.index, f));
    const untracked = Object.keys(s.work).filter((f) => !Object.hasOwn(s.index, f));
    const lines = [`On branch ${s.head}`];
    if (staged.length) lines.push("Changes to be committed:", ...staged.sort().map((f) => `\t${Object.hasOwn(s.index, f) ? (Object.hasOwn(head, f) ? "modified" : "new file") : "deleted"}:   ${f}`));
    if (changed.length) lines.push("Changes not staged for commit:", ...changed.sort().map((f) => `\t${Object.hasOwn(s.work, f) ? "modified" : "deleted"}:   ${f}`));
    if (untracked.length) lines.push("Untracked files:", ...untracked.sort().map((f) => `\t${f}`));
    if (lines.length === 1) lines.push("nothing to commit, working tree clean");
    return ok(lines.join("\n"));
  }
  if (sub === "diff") {
    if (flags.includes("--staged") || flags.includes("--cached")) return ok(diffText(headFiles(s), s.index));
    if (plain[0]) {
      const h = resolve(s, plain[0]);
      if (!h) return err(`fatal: ambiguous argument '${plain[0]}'`);
      return ok(diffText(s.commits[h].files, s.work));
    }
    const tracked = Object.fromEntries(Object.entries(s.work).filter(([f]) => Object.hasOwn(s.index, f)));
    return ok(diffText(s.index, tracked));
  }
  return err(`git: '${sub}' is not a git command.`);
}

function rebase(s: GitState, onto: string): GitStep {
  const target = resolve(s, onto);
  const tip = tipOf(s);
  if (!target || !tip) return { state: s, out: `fatal: invalid upstream '${onto}'`, result: "error" };
  if (dirty(s)) return { state: s, out: "error: cannot rebase: You have unstaged changes.", result: "error" };
  if (isAncestor(s, tip, target)) {
    s.branches[s.head] = target;
    moveTo(s, target);
    return { state: s, out: `Successfully rebased and updated refs/heads/${s.head}.`, result: "ok" };
  }
  const base = mergeBase(s, tip, target);
  const theirs = ancestors(s, target);
  const mine = topo(s, [tip]).filter((h) => !theirs.has(h)).reverse();
  let at = target;
  for (const h of mine) {
    const c = s.commits[h];
    const parent = c.parents[0] ? s.commits[c.parents[0]].files : base ? s.commits[base].files : {};
    const { files, conflicts } = threeWay(parent, s.commits[at].files, c.files, c.msg);
    if (conflicts.length) return { state: s, out: `CONFLICT (content): Merge conflict in ${conflicts[0]}\nerror: could not apply ${h}... ${c.msg}`, result: "conflict" };
    at = newCommit(s, [at], files, c.msg);
  }
  s.branches[s.head] = at;
  moveTo(s, at);
  return { state: s, out: `Successfully rebased and updated refs/heads/${s.head}.`, result: "ok" };
}

function gh(s: GitState, args: string[]): GitStep {
  const [area, verb, ...rest] = args;
  const err = (out: string): GitStep => ({ state: s, out, result: "error" });
  if (area !== "pr") return err(`unknown command "${area}" for "gh"`);
  if (verb === "list") {
    const open = s.prs.filter((p) => p.state === "OPEN");
    return { state: s, out: open.map((p) => `#${p.n}  ${p.title}  ${p.head}`).join("\n") || "no open pull requests", result: "ok" };
  }
  const n = Number(rest.find((a) => /^\d+$/.test(a)));
  const pr = s.prs.find((p) => p.n === n);
  if (!pr) return err(`GraphQL: Could not resolve to a PullRequest with the number of ${n}.`);
  if (verb === "view") {
    const state = { OPEN: "Open", MERGED: "Merged", CLOSED: "Closed" }[pr.state ?? "OPEN"];
    return { state: s, out: `${pr.title} #${pr.n}\n${state} • ${pr.base} ← ${pr.head}`, result: "ok" };
  }
  if (verb === "merge") {
    if (!s.remote) return err("no remote");
    if (pr.state !== "OPEN") return err(`Pull request #${n} was already merged or closed`);
    const head = s.remote[pr.head];
    const base = s.remote[pr.base];
    if (isAncestor(s, head, base)) {
      pr.state = "MERGED";
      return { state: s, out: `✓ Merged pull request #${n}`, result: "ok" };
    }
    const mb = mergeBase(s, base, head);
    const { files, conflicts } = threeWay(mb ? s.commits[mb].files : {}, s.commits[base].files, s.commits[head].files, pr.head);
    if (conflicts.length) return { state: s, out: `X Pull request #${n} is not mergeable: the merge commit cannot be cleanly created.`, result: "conflict" };
    s.remote[pr.base] = newCommit(s, [base, head], files, `Merge pull request #${n} from team/${pr.head}`);
    pr.state = "MERGED";
    return { state: s, out: `✓ Merged pull request #${n} (${pr.title})`, result: "ok" };
  }
  return err(`unknown command "${verb}" for "gh pr"`);
}

/** 명령 한 줄을 실행해요. 앞 상태는 그대로 두고 새 상태를 돌려줘요. */
export function runGit(before: GitState, line: string): GitStep {
  const s = clone(before);
  const echo = /^echo\s+(["'])(.*)\1\s*(>>?)\s*(\S+)$/.exec(line.trim());
  if (echo) {
    const [, , text, op, file] = echo;
    s.work[file] = op === ">>" && Object.hasOwn(s.work, file) ? s.work[file] + "\n" + text : text;
    return { state: s, out: "", result: "ok" };
  }
  const w = words(line);
  if (w[0] === "git") return git(s, w.slice(1));
  if (w[0] === "gh") return gh(s, w.slice(1));
  if (w[0] === "cat") return { state: s, out: w.slice(1).map((f) => s.work[f] ?? `cat: ${f}: No such file or directory`).join("\n"), result: "ok" };
  return { state: s, out: `bash: ${w[0]}: command not found`, result: "error" };
}

export function runAllGit(start: GitStart, lines: string[]): GitStep[] {
  const frames: GitStep[] = [{ state: startGit(start), out: "", result: "ok" }];
  for (const line of lines) frames.push(runGit(frames[frames.length - 1].state, line));
  return frames;
}

/** 새것부터. 부모보다 자식이 먼저 와요. */
export function topo(s: GitState, roots: string[]): string[] {
  const all = new Set<string>();
  for (const r of roots) for (const h of ancestors(s, r)) all.add(h);
  const depth = new Map<string, number>();
  const d = (h: string): number => {
    if (depth.has(h)) return depth.get(h) as number;
    const v = 1 + Math.max(0, ...s.commits[h].parents.map(d));
    depth.set(h, v);
    return v;
  };
  return [...all].sort((a, b) => d(b) - d(a) || a.localeCompare(b));
}

/** 이 커밋을 가리키는 이름표: 브랜치, origin/…, github/… */
export function labels(s: GitState, h: string): { name: string; kind: "local" | "tracking" | "remote"; head: boolean }[] {
  const out: { name: string; kind: "local" | "tracking" | "remote"; head: boolean }[] = [];
  for (const [b, t] of Object.entries(s.branches)) if (t === h) out.push({ name: b, kind: "local", head: b === s.head });
  for (const [b, t] of Object.entries(s.tracking)) if (t === h) out.push({ name: b, kind: "tracking", head: false });
  for (const [b, t] of Object.entries(s.remote ?? {})) if (t === h) out.push({ name: b, kind: "remote", head: false });
  return out;
}

/** 파일을 어느 자리에서 읽을지: work, index, head, 브랜치, origin/…, github/… */
export function filesAt(s: GitState, where: string): Files | null {
  if (where === "work") return s.work;
  if (where === "index") return s.index;
  if (where === "head") return headFiles(s);
  if (where.startsWith("github/")) {
    const h = s.remote?.[where.slice(7)];
    return h ? s.commits[h].files : null;
  }
  const h = resolve(s, where);
  return h ? s.commits[h].files : null;
}

/** 예측 문제의 정답을 계산해요. 교안 데이터의 answer와 같아야 검사를 통과해요. */
export function measureGit(step: GitStep, expect: GitExpect, start: GitState): string {
  const s = step.state;
  let raw = "";
  if (expect.file) raw = filesAt(s, expect.in ?? "work")?.[expect.file] ?? "없음";
  else if (expect.tip) {
    const h = expect.tip.startsWith("github/") ? s.remote?.[expect.tip.slice(7)] : resolve(s, expect.tip);
    raw = h ? s.commits[h].msg : "없음";
  } else if (expect.head) raw = s.head;
  else if (expect.result) raw = step.result;
  else if (expect.hash) {
    const was = Object.values(start.commits).find((c) => c.msg === expect.hash);
    const now = [...reachable(s)].map((h) => s.commits[h]).filter((c) => c.msg === expect.hash);
    raw = was && now.some((c) => c.hash === was.hash) ? "same" : "new";
  } else if (expect.pr !== undefined) {
    const pr = s.prs.find((p) => p.n === expect.pr);
    raw = pr ? String(pr[expect.field ?? "base"]) : "없음";
  } else if (expect.count) raw = String(ancestors(s, resolve(s, expect.count)).size);
  else if (expect.parents) {
    const c = [...reachable(s)].map((h) => s.commits[h]).find((x) => x.msg === expect.parents);
    raw = c ? String(c.parents.length) : "없음";
  } else if (expect.outLine) {
    const p = expect.outLine;
    const line = step.out.split("\n").find((l) => l.startsWith(p) && !l.startsWith(p.repeat(3)));
    raw = line ? line.slice(p.length) : "없음";
  }
  return expect.map && Object.hasOwn(expect.map, raw) ? expect.map[raw] : raw;
}
