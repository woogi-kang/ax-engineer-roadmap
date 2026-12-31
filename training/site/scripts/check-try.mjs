// 직접 해 보기 새 장면(content/experiments/*.json)을 검사해요.
// 형식, 정답이 보기 안에 있는지, 터미널·Git 흉내나 실제 파이썬, PGlite(SQL), pandas로 계산한 결과가 데이터와 같은지 봐요.
// React 장면은 강의 코드를 실제 React로 다시 돌려서, 기록(content/experiments/recorded)과 정답이 그대로인지 봐요.
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
// Node 22.18 이전(Cloudflare Pages 기본 22.16)은 .ts를 바로 읽지 못해요. 그때는 타입 지우기를 켜고 이 검사를 다시 실행해요.
let sim;
let gsim;
let rsim;
try {
  sim = await import("../lib/term-sim.ts");
  gsim = await import("../lib/git-sim.ts");
  rsim = await import("../lib/react-scene.ts");
} catch (e) {
  if (e?.code !== "ERR_UNKNOWN_FILE_EXTENSION" || process.execArgv.includes("--experimental-strip-types")) throw e;
  const again = spawnSync(process.execPath, ["--experimental-strip-types", "--disable-warning=ExperimentalWarning", ...process.execArgv, fileURLToPath(import.meta.url)], { stdio: "inherit" });
  process.exit(again.status ?? 1);
}
const { runAll, run, measure } = sim;
const { runAllGit, runGit, measureGit } = gsim;

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const DIR = path.join(SITE, "content/experiments");
const old = JSON.parse(fs.readFileSync(path.join(SITE, "content/experiments.json"), "utf8"));
const errors = [];
const jobs = [];
const tables = [];
const fail = (name, msg) => errors.push(`${name}: ${msg}`);
const text = (v) => typeof v === "string" && v.trim().length > 0;

function question(name, q, where) {
  if (!q || !text(q.ask) || !text(q.why)) return fail(name, `${where}에 ask와 why가 있어야 해요.`);
  if (!Array.isArray(q.options) || q.options.length < 2 || q.options.length > 4) fail(name, `${where} 보기는 2~4개예요.`);
  else if (new Set(q.options).size !== q.options.length) fail(name, `${where} 보기가 겹쳐요.`);
  if (!q.options?.includes(q.answer)) fail(name, `${where} 정답이 보기 안에 없어요.`);
}

// React 장면: 조건 조합마다 질문이 있고, 다시 돌린 기록이 파일과 같고, 글의 {값}이 모두 채워지고, 정답이 기록에 있어야 해요.
let madeAll;
function rerun() {
  if (madeAll) return madeAll;
  const strip = process.execArgv.includes("--experimental-strip-types") ? ["--experimental-strip-types", "--disable-warning=ExperimentalWarning"] : [];
  const r = spawnSync(process.execPath, [...strip, "--disable-warning=MODULE_TYPELESS_PACKAGE_JSON", path.join(SITE, "scripts/record-react.mjs"), "--print"], { encoding: "utf8", maxBuffer: 1 << 28, timeout: 180_000 });
  if (r.status !== 0) { errors.push("React 기록 실패: " + (r.error?.message ?? r.stderr)); return (madeAll = {}); }
  return (madeAll = JSON.parse(r.stdout));
}
// 잘못 적은 이름은 조용히 무시되기 쉬워요. 여기 없는 이름은 오류로 알려요.
const REACT_KEYS = {
  scene: ["scene", "slide", "name", "title", "why", "intro", "file", "code", "setup", "mount", "fetch", "storage", "read", "view", "foot", "knobs", "steps", "predict", "again", "cases"],
  step: ["only", "do", "at", "line", "label", "note"],
  case: ["set", "ask", "options", "answer", "why", "expect", "after", "again"],
};
function checkReact(name, dir, i, data, saved) {
  const { caseKey, codeOf, fill, lineOf, mismatch, stepsOf } = rsim;
  const before = errors.length;
  const known = (o, kind, where) => { for (const k of Object.keys(o)) if (!REACT_KEYS[kind].includes(k)) fail(name, `${where}에 모르는 이름 ${k}가 있어요.`); };
  known(data, "scene", "장면");
  for (const key of ["title", "why", "intro", "file", "mount"]) if (!text(data[key])) fail(name, key + "가 비었어요.");
  if (!Array.isArray(data.code) || !data.code.length || !Array.isArray(data.steps) || data.steps.length < 2 || !Array.isArray(data.cases)) return fail(name, "code, 두 개 이상의 steps, cases가 있어야 해요.");
  if (!Array.isArray(data.knobs)) return fail(name, "바꿔 볼 조건 knobs가 있어야 해요. 없으면 []로 적어요.");
  if (!data.view?.length || data.view.some((v) => !["screen", "vars", "queue", "comps"].includes(v))) fail(name, "view에는 screen, vars, queue, comps만 적어요.");
  if (!!data.read?.length !== !!data.view?.includes("vars")) fail(name, "read와 view의 vars는 같이 있어야 해요.");
  const steps = [...data.steps, ...(data.again ? [data.again] : [])];
  for (const [i, s] of steps.entries()) {
    known(s, "step", `${i + 1}단계`);
    for (const [k, v] of Object.entries(s.only ?? {})) if (!data.knobs.find((x) => x.id === k)?.options.some((o) => o.id === v)) fail(name, `${i + 1}단계 only의 ${k}: ${v}는 없는 조건이에요.`);
    if (s === data.again && s.only) fail(name, "again에는 only를 쓸 수 없어요.");
    for (const key of ["do", "line", "label", "note"]) {
      if (!s[key]?.by) continue;
      const k = data.knobs.find((x) => x.id === s[key].by);
      const want = k?.options.map((o) => o.id).sort().join();
      if (!k || Object.keys(s[key]).filter((x) => x !== "by").sort().join() !== want) fail(name, `${i + 1}단계 ${key}의 by는 조건 이름이고, 고르는 값마다 하나씩 적어야 해요.`);
    }
  }
  const combos = (data.knobs ?? []).reduce((all, k) => all.flatMap((c) => k.options.map((o) => ({ ...c, [k.id]: o.id }))), [{}]);
  const keys = (data.cases ?? []).map((c) => caseKey(data, c.set));
  for (const c of combos) if (keys.filter((k) => k === caseKey(data, c)).length !== 1) fail(name, `조건 ${caseKey(data, c)}의 질문이 cases에 꼭 하나 있어야 해요.`);
  if (keys.length !== combos.length) fail(name, "knobs에 없는 조건이 cases에 있어요.");
  for (const c of data.cases) {
    known(c, "case", `cases ${caseKey(data, c.set)}`);
    question(name, c, `cases ${caseKey(data, c.set)}`);
    if (!!c.again !== !!data.again) fail(name, "again 단계와 cases의 again 질문은 같이 있어야 해요.");
    if (c.again) question(name, c.again, `cases ${caseKey(data, c.set)}의 again`);
    const after = c.after ?? data.predict?.after;
    if (!Number.isInteger(after) || after < 1 || after > stepsOf(data, c.set).length) fail(name, `조건 ${caseKey(data, c.set)}의 after는 1부터 단계 수까지예요.`);
  }
  if (errors.length > before) return;
  const made = rerun()[dir]?.[i];
  if (!made || made.error) return fail(name, `React로 돌리지 못했어요 → ${made?.error ?? "결과가 없어요"}`);
  if (JSON.stringify(made) !== JSON.stringify(saved)) return fail(name, `기록이 실제 실행과 달라요. node scripts/record-react.mjs ${dir}을 돌리고 바뀐 값에 맞춰 설명도 고치세요.`);
  for (const c of data.cases) {
    const key = caseKey(data, c.set);
    const frames = made[key];
    const code = codeOf(data, c.set);
    for (const [i, s] of [...stepsOf(data, c.set), ...(data.again ? [data.again] : [])].entries()) {
      const line = lineOf(s, c.set);
      if (line !== 0 && !text(code[line - 1])) fail(name, `조건 ${key} ${i + 1}단계의 line ${line}은 빈 줄이거나 없는 줄이에요(코드는 ${code.length}줄).`);
      for (const part of ["label", "note"]) {
        const got = fill(s[part], c.set, frames[i + 1], frames[i]);
        if (!text(got) || /[{}]/.test(got)) fail(name, `조건 ${key} ${i + 1}단계 ${part}를 채우지 못했어요 → ${got}`);
      }
    }
    const after = c.after ?? data.predict.after;
    const bad = mismatch(c, frames[after], frames[after - 1]);
    if (bad) fail(name, `조건 ${key} 정답이 기록과 달라요 → ${bad}`);
    const more = c.again && mismatch(c.again, frames.at(-1), frames.at(-2));
    if (more) fail(name, `조건 ${key} again 정답이 기록과 달라요 → ${more}`);
    reactCount++;
  }
}

// 옛 틀의 글은 `코드`를 코드 모양으로 그려요. 짝이 안 맞는 백틱은 글자 그대로 보여요.
for (const [dir, scene] of Object.entries(old)) for (const s of Object.values(scene).flat(3))
  if (typeof s === "string" && (s.match(/`/g) ?? []).length % 2) fail(dir, `짝이 안 맞는 백틱: ${s.slice(0, 50)}`);

let reactCount = 0;
const listed = fs.readdirSync(DIR, { recursive: true }).filter((f) => f.endsWith(".json")); // 번외는 extras/주제.json이에요.
const files = listed.filter((f) => !f.startsWith("recorded" + path.sep));
for (const f of listed) if (f.startsWith("recorded" + path.sep) && !files.includes(f.slice(9))) fail(f, "장면 파일이 없는 기록이에요. 지우세요.");
const scenes = files.flatMap((file) => {
  const dir = file.replace(/\.json$/, "");
  const data = JSON.parse(fs.readFileSync(path.join(DIR, file), "utf8"));
  if (Object.hasOwn(old, dir)) fail(dir, "experiments.json에도 같은 수업이 있어요. 한쪽만 두세요.");
  return data.scenes ? data.scenes.map((d, i) => ({ dir, i, name: `${dir} ${i + 1}번 장면`, data: d })) : [{ dir, i: 0, name: dir, data }];
});
const slideCount = (dir) => { const f = path.join(SITE, "..", dir, "slides/deck.json"); return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")).order.length : 0; };
for (const { dir, i, name, data } of scenes) {
  if (!Number.isInteger(data.slide) || data.slide < 1 || data.slide > slideCount(dir)) fail(name, `slide는 1~${slideCount(dir)}쪽 중 하나예요.`);
  if (data.scene === "react") {
    const file = path.join(DIR, "recorded", dir + ".json");
    checkReact(name, dir, i, data, fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8"))[i] : null);
    continue;
  }
  for (const key of ["title", "why", "intro"]) if (!text(data[key])) fail(name, key + "가 비었어요.");
  if (!Array.isArray(data.steps) || data.steps.length < 2) { fail(name, "단계가 두 개 이상 있어야 해요."); continue; }
  for (const [i, step] of data.steps.entries()) if (!text(step.note)) fail(name, `${i + 1}단계 note가 비었어요.`);
  question(name, data.predict, "predict");
  question(name, data.again, "again");
  const after = data.predict?.after;
  if (!Number.isInteger(after) || after < 1 || after > data.steps.length) fail(name, "predict.after는 1부터 단계 수까지예요.");

  if (data.scene === "terminal") {
    if (!data.start?.tree || typeof data.start.cwd !== "string") { fail(name, "start에 cwd와 tree가 있어야 해요."); continue; }
    const frames = runAll(data.start, data.steps.map((s) => s.run));
    for (const [i, frame] of frames.entries()) {
      if (i && /^(bash|\w+): /.test(frame.out) && !data.steps[i - 1].error) fail(name, `${i}단계 명령이 실패해요 → ${frame.out}`);
    }
    if (!data.predict.expect) fail(name, "터미널 예측에는 expect가 있어야 해요.");
    else {
      const got = measure(frames[after].state, data.predict.expect);
      if (got !== data.predict.answer) fail(name, `predict 정답은 ${data.predict.answer}인데 실행하면 ${got}이에요.`);
    }
    if (!text(data.again.run) || !data.again.expect) fail(name, "again에는 run과 expect가 있어야 해요.");
    else {
      const extra = run(frames[frames.length - 1].state, data.again.run);
      if (extra.out) fail(name, `again 명령이 실패해요 → ${extra.out}`);
      const got = measure(extra.state, data.again.expect);
      if (got !== data.again.answer) fail(name, `again 정답은 ${data.again.answer}인데 실행하면 ${got}이에요.`);
    }
  } else if (data.scene === "code") {
    if (data.lang !== "python") fail(name, "코드 장면은 지금 python만 검사해요.");
    if (!Array.isArray(data.code) || !data.code.length) { fail(name, "code가 비었어요."); continue; }
    let line = 0;
    for (const [i, step] of data.steps.entries()) {
      if (!Number.isInteger(step.line) || step.line < line || step.line > data.code.length) fail(name, `${i + 1}단계 line이 순서에 맞지 않아요.`);
      line = step.line;
      jobs.push({ name, where: `${i + 1}단계`, code: data.code, line: step.line, rows: step.rows, share: step.share, apart: step.apart, out: step.out });
    }
    jobs.push({ name, where: "predict", code: data.code, line: data.steps[after - 1]?.line, expr: data.predict.expr, answer: data.predict.answer });
    if (!Array.isArray(data.again.code)) fail(name, "again.code가 없어요.");
    else jobs.push({ name, where: "again", code: data.again.code, line: data.again.code.length, rows: data.again.rows, share: data.again.share, apart: data.again.apart, out: data.again.out, expr: data.again.expr, answer: data.again.answer });
  } else if (data.scene === "git") {
    if (!data.start?.commits || !data.start.head) { fail(name, "start에 commits와 head가 있어야 해요."); continue; }
    const frames = runAllGit(data.start, data.steps.map((s) => s.run));
    for (const [i, frame] of frames.entries()) {
      if (i && frame.result === "error" && !data.steps[i - 1].error) fail(name, `${i}단계 명령이 실패해요 → ${frame.out}`);
    }
    if (!data.predict.expect) fail(name, "Git 예측에는 expect가 있어야 해요.");
    else {
      const got = measureGit(frames[after], data.predict.expect, frames[0].state);
      if (got !== data.predict.answer) fail(name, `predict 정답은 ${data.predict.answer}인데 실행하면 ${got}이에요.`);
    }
    if (!text(data.again.run) || !data.again.expect) fail(name, "again에는 run과 expect가 있어야 해요.");
    else {
      const extra = runGit(frames[frames.length - 1].state, data.again.run);
      if (extra.result === "error" && !data.again.error) fail(name, `again 명령이 실패해요 → ${extra.out}`);
      const got = measureGit(extra, data.again.expect, frames[0].state);
      if (got !== data.again.answer) fail(name, `again 정답은 ${data.again.answer}인데 실행하면 ${got}이에요.`);
    }
  } else if (data.scene === "table") {
    if (!["sql", "python"].includes(data.lang)) fail(name, "표 장면의 lang은 sql 또는 python이에요.");
    if (!Array.isArray(data.setup) || !data.start || typeof data.start !== "object") { fail(name, "setup과 start가 있어야 해요."); continue; }
    for (const [i, step] of data.steps.entries()) if (!text(step.run)) fail(name, `${i + 1}단계 run이 비었어요.`);
    if (!text(data.predict.expr) || !text(data.again.expr) || !text(data.again.run)) fail(name, "predict.expr, again.run, again.expr가 있어야 해요.");
    tables.push({ name, data });
  } else fail(name, "scene은 terminal, code, git, table, react 중 하나예요.");
}

// 표 장면: 단계마다 적힌 표·결과·명령 결과 글자를 실제로 실행한 값과 맞춰 봐요. 바뀐 표만 적고 나머지는 앞 단계를 이어받아요.
const cellText = (v) => (v === null || v === undefined ? null : String(v));
const sameTable = (want, got, ordered) => {
  if (JSON.stringify(want.cols) !== JSON.stringify(got.cols)) return `열이 ${JSON.stringify(got.cols)}이에요.`;
  const a = want.rows.map((r) => JSON.stringify(r.map(cellText)));
  const b = got.rows.map((r) => JSON.stringify(r.map(cellText)));
  if (!ordered) { a.sort(); b.sort(); }
  return JSON.stringify(a) === JSON.stringify(b) ? "" : `행이 ${b.join(" ")}이에요.`;
};
function walk(data) {
  // 단계별로 그때 보여야 할 표 전체를 돌려줘요. 마지막은 한 번 더(again)예요.
  const out = [];
  let tables = { ...data.start };
  for (const step of [...data.steps, data.again]) {
    tables = { ...tables, ...(step.tables ?? {}) };
    out.push({ step, tables });
  }
  return out;
}

async function checkSql({ name, data }) {
  const { PGlite } = await import("@electric-sql/pglite");
  const { rawParsers, tag } = await import("../engines/sql-core.mjs");
  const db = new PGlite({ parsers: rawParsers() });
  const q = async (sql) => {
    try {
      return { r: await db.query(sql) };
    } catch (e) {
      return { e };
    }
  };
  const read = async (t) => {
    const { r, e } = await q(`SELECT * FROM ${t}`);
    if (e) return e.code === "25P02" ? null : { error: e.message };
    return { cols: r.fields.map((f) => f.name), rows: r.rows.map((row) => r.fields.map((f) => row[f.name])) };
  };
  await db.exec("SET TIME ZONE 'Etc/UTC';");
  for (const sql of data.setup) {
    const { e } = await q(sql);
    if (e) return fail(name, `setup 실패 → ${e.message}`);
  }
  for (const [t, want] of Object.entries(data.start)) {
    const got = await read(t);
    if (!got || got.error) fail(name, `시작 표 ${t}를 읽지 못해요.`);
    else if (sameTable(want, got, false)) fail(name, `시작 표 ${t}: ${sameTable(want, got, false)}`);
  }
  const steps = walk(data);
  for (const [i, { step, tables }] of steps.entries()) {
    const where = i < data.steps.length ? `${i + 1}단계` : "again";
    const { r, e } = await q(step.run);
    const out = e ? `ERROR:  ${e.message}` : r.fields.length ? "" : tag(step.run, r);
    if ((step.out ?? "") !== out && !(r?.fields.length && step.out === undefined)) fail(name, `${where} 명령 결과는 ${JSON.stringify(out)}이에요.`);
    if (step.result) {
      if (!r?.fields.length) fail(name, `${where}에 조회 결과가 없어요.`);
      else {
        const got = { cols: r.fields.map((f) => f.name), rows: r.rows.map((row) => r.fields.map((f) => row[f.name])) };
        const bad = sameTable(step.result, got, true);
        if (bad) fail(name, `${where} 결과: ${bad}`);
      }
    } else if (r?.fields.length) fail(name, `${where}는 조회라서 result를 적어야 해요.`);
    for (const [t, want] of Object.entries(tables)) {
      const got = await read(t);
      if (got === null) continue; // 오류로 멈춘 트랜잭션 안에서는 읽을 수 없어요.
      if (got.error) fail(name, `${where} 표 ${t}: ${got.error}`);
      else if (sameTable(want, got, false)) fail(name, `${where} 표 ${t}: ${sameTable(want, got, false)}`);
    }
    const ask = i + 1 === data.predict.after ? data.predict : i === data.steps.length ? data.again : null;
    if (ask) {
      const res = await q(ask.expr);
      const got = res.e ? `오류 ${res.e.message}` : cellText(Object.values(res.r.rows[0] ?? {})[0]);
      if (got !== ask.answer) fail(name, `${where === "again" ? "again" : "predict"} 정답은 ${ask.answer}인데 실행하면 ${got}이에요.`);
    }
  }
  await db.close();
}

const PANDAS = String.raw`
import io, json, sys, contextlib, math
try:
    import pandas as pd
except ImportError:
    print(json.dumps({"skip": True})); sys.exit(0)
def cell(v):
    if v is None: return None
    try:
        if pd.isna(v): return None
    except (TypeError, ValueError):
        pass
    if hasattr(v, "item"): v = v.item()
    return str(v)
def table(v):
    if isinstance(v, pd.Series):
        v = v.to_frame() if v.name is not None else v.to_frame("0")
        v = v.reset_index() if not isinstance(v.index, pd.RangeIndex) else v
    elif isinstance(v, pd.DataFrame):
        v = v.reset_index() if not isinstance(v.index, pd.RangeIndex) or v.index.name else v
    else:
        return None
    return {"cols": [str(c) for c in v.columns], "rows": [[cell(x) for x in row] for row in v.itertuples(index=False, name=None)]}
errs = []
def same(want, got, ordered):
    if want["cols"] != got["cols"]: return f"열이 {got['cols']}이에요."
    a = [json.dumps([None if c is None else str(c) for c in r], ensure_ascii=False) for r in want["rows"]]
    b = [json.dumps(r, ensure_ascii=False) for r in got["rows"]]
    if not ordered: a, b = sorted(a), sorted(b)
    return "" if a == b else f"행이 {' '.join(b)}이에요."
for job in json.load(sys.stdin):
    name, data = job["name"], job["data"]
    env = {"pd": pd}
    try:
        exec("\n".join(data["setup"]), env)
    except Exception as e:
        errs.append(f"{name}: setup 실행 오류 {e!r}"); continue
    for t, want in data["start"].items():
        bad = same(want, table(env[t]), False)
        if bad: errs.append(f"{name}: 시작 표 {t}: {bad}")
    for i, (step, tables) in enumerate(job["walk"]):
        where = f"{i + 1}단계" if i < len(data["steps"]) else "again"
        buf = io.StringIO(); val = None
        try:
            with contextlib.redirect_stdout(buf):
                try:
                    code = compile(step["run"], "<step>", "eval")
                    val = eval(code, env)
                except SyntaxError:
                    exec(step["run"], env)
        except Exception as e:
            errs.append(f"{name} {where}: 실행 오류 {e!r}"); continue
        out = buf.getvalue().rstrip("\n")
        if step.get("out", "") != out: errs.append(f"{name} {where}: 출력이 {out!r}이에요.")
        if step.get("result") is not None:
            got = table(val)
            if got is None: errs.append(f"{name} {where}: 결과가 표가 아니에요({type(val).__name__}).")
            else:
                bad = same(step["result"], got, True)
                if bad: errs.append(f"{name} {where} 결과: {bad}")
        for t, want in tables.items():
            got = table(env.get(t))
            if got is None: errs.append(f"{name} {where}: {t}가 표가 아니에요."); continue
            bad = same(want, got, True)
            if bad: errs.append(f"{name} {where} 표 {t}: {bad}")
        ask = data["predict"] if i + 1 == data["predict"]["after"] else data["again"] if i == len(data["steps"]) else None
        if ask:
            try: got = str(eval(ask["expr"], env))
            except Exception as e: got = f"오류 {e!r}"
            if got != ask["answer"]: errs.append(f"{name} {where}: 정답은 {ask['answer']}인데 실행하면 {got}이에요.")
print(json.dumps({"errs": errs}, ensure_ascii=False))
`;

// 코드 장면: 줄을 실제로 실행해서 표의 값, 같은 객체인지, 출력, 정답을 맞춰 봐요.
const PY = String.raw`
import io, json, sys, contextlib
errs = []
for job in json.load(sys.stdin):
    tag = job["name"] + " " + job["where"]
    env = {}
    try:
        # 앞줄이 찍은 글이 결과 JSON에 섞이지 않게 따로 받아 버려요.
        with contextlib.redirect_stdout(io.StringIO()):
            exec("\n".join(job["code"][: job["line"] - 1]), env)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exec(job["code"][job["line"] - 1], env)
    except Exception as e:
        errs.append(f"{tag}: 실행 오류 {e!r}"); continue
    if job.get("out") is not None and buf.getvalue().rstrip("\n") != job["out"]:
        errs.append(f"{tag}: 출력이 {buf.getvalue().rstrip()!r}이에요.")
    for row in job.get("rows") or []:
        got = repr(eval(row["name"], env))
        if got != row["value"]: errs.append(f"{tag}: {row['name']}은 {got}이에요.")
    for x, y in job.get("share") or []:
        if eval(x, env) is not eval(y, env): errs.append(f"{tag}: {x}와 {y}는 같은 객체가 아니에요.")
    for x, y in job.get("apart") or []:
        if eval(x, env) is eval(y, env): errs.append(f"{tag}: {x}와 {y}는 같은 객체예요.")
    if job.get("expr"):
        got = str(eval(job["expr"], env))
        if got != job["answer"]: errs.append(f"{tag}: 정답은 {job['answer']}인데 실행하면 {got}이에요.")
print(json.dumps(errs, ensure_ascii=False))
`;
if (jobs.length) {
  const py = spawnSync("python3", ["-I", "-c", PY], { input: JSON.stringify(jobs), encoding: "utf8" });
  if (py.status !== 0) errors.push("파이썬 검사 실패: " + py.stderr);
  else errors.push(...JSON.parse(py.stdout));
}

// 표 장면 실행
let sqlCount = 0;
const pandasJobs = [];
for (const t of tables) {
  if (t.data.lang === "sql") {
    await checkSql(t);
    sqlCount++;
  } else pandasJobs.push({ name: t.name, data: t.data, walk: walk(t.data).map(({ step, tables }) => [step, tables]) });
}
let pandasNote = "";
if (pandasJobs.length) {
  const py = spawnSync("python3", ["-I", "-c", PANDAS], { input: JSON.stringify(pandasJobs), encoding: "utf8" });
  if (py.status !== 0) errors.push("pandas 검사 실패: " + py.stderr);
  else {
    const res = JSON.parse(py.stdout);
    // pandas가 없는 빌드 환경(Cloudflare Pages)에서는 건너뛰어요. CI(training.yml)는 pandas를 깔고 확인해요.
    if (res.skip) pandasNote = `, pandas가 없어 ${pandasJobs.length}개는 건너뜀`;
    else errors.push(...res.errs);
  }
}

if (errors.length) {
  console.error(errors.join("\n"));
  process.exit(1);
}
console.log(`직접 해 보기 새 장면 ${scenes.length}개 검사 통과 (파이썬 확인 ${jobs.length}건, SQL 장면 ${sqlCount}개, pandas 장면 ${pandasJobs.length}개${pandasNote}, React 조건 ${reactCount}개)`);
