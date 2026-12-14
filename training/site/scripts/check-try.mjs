// 직접 해 보기 새 장면(content/experiments/*.json)을 검사해요.
// 형식, 정답이 보기 안에 있는지, 터미널 흉내나 실제 파이썬으로 계산한 결과가 데이터와 같은지 봐요.
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
// Node 22.18 이전(Cloudflare Pages 기본 22.16)은 .ts를 바로 읽지 못해요. 그때는 타입 지우기를 켜고 이 검사를 다시 실행해요.
let sim;
try {
  sim = await import("../lib/term-sim.ts");
} catch (e) {
  if (e?.code !== "ERR_UNKNOWN_FILE_EXTENSION" || process.execArgv.includes("--experimental-strip-types")) throw e;
  const again = spawnSync(process.execPath, ["--experimental-strip-types", "--disable-warning=ExperimentalWarning", ...process.execArgv, fileURLToPath(import.meta.url)], { stdio: "inherit" });
  process.exit(again.status ?? 1);
}
const { runAll, run, measure } = sim;

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const DIR = path.join(SITE, "content/experiments");
const old = JSON.parse(fs.readFileSync(path.join(SITE, "content/experiments.json"), "utf8"));
const errors = [];
const jobs = [];
const fail = (name, msg) => errors.push(`${name}: ${msg}`);
const text = (v) => typeof v === "string" && v.trim().length > 0;

function question(name, q, where) {
  if (!q || !text(q.ask) || !text(q.why)) return fail(name, `${where}에 ask와 why가 있어야 해요.`);
  if (!Array.isArray(q.options) || q.options.length < 2 || q.options.length > 4) fail(name, `${where} 보기는 2~4개예요.`);
  else if (new Set(q.options).size !== q.options.length) fail(name, `${where} 보기가 겹쳐요.`);
  if (!q.options?.includes(q.answer)) fail(name, `${where} 정답이 보기 안에 없어요.`);
}

const files = fs.existsSync(DIR) ? fs.readdirSync(DIR).filter((f) => f.endsWith(".json")) : [];
for (const file of files) {
  const name = file.replace(/\.json$/, "");
  const data = JSON.parse(fs.readFileSync(path.join(DIR, file), "utf8"));
  if (Object.hasOwn(old, name)) fail(name, "experiments.json에도 같은 수업이 있어요. 한쪽만 두세요.");
  if (!Number.isInteger(data.slide) || data.slide < 1) fail(name, "slide는 슬라이드 쪽 번호예요.");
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
  } else fail(name, "scene은 terminal 또는 code예요.");
}

// 코드 장면: 줄을 실제로 실행해서 표의 값, 같은 객체인지, 출력, 정답을 맞춰 봐요.
const PY = String.raw`
import io, json, sys, contextlib
errs = []
for job in json.load(sys.stdin):
    tag = job["name"] + " " + job["where"]
    env = {}
    try:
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

if (errors.length) {
  console.error(errors.join("\n"));
  process.exit(1);
}
console.log(`직접 해 보기 새 장면 ${files.length}개 검사 통과 (파이썬 확인 ${jobs.length}건)`);
