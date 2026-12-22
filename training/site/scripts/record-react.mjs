// React 장면을 실제 React로 돌려 값을 기록해요: node scripts/record-react.mjs [폴더 일부]
// content/experiments/<폴더>.json의 코드를 돌려 content/experiments/recorded/<폴더>.json을 써요. 코드나 단계를 고치면 다시 돌려요.
// --print를 주면 파일을 쓰지 않고 결과를 내보내요. check-try.mjs가 기록과 견줄 때 써요.
// (작은 DOM이 전역 window를 만들어서, 검사와 같은 프로세스에서 돌리면 PGlite가 브라우저로 착각해요.)
import fs from "node:fs";
import path from "node:path";
import { record } from "./react-tape.mjs";

const DIR = path.resolve(import.meta.dirname, "../content/experiments");
const OUT = path.join(DIR, "recorded");
const print = process.argv.includes("--print");
const only = process.argv.slice(2).find((a) => !a.startsWith("--")) ?? "";
const all = {};
for (const file of fs.readdirSync(DIR, { recursive: true }).filter((f) => f.endsWith(".json") && !f.startsWith("recorded" + path.sep) && f.includes(only))) {
  const data = JSON.parse(fs.readFileSync(path.join(DIR, file), "utf8"));
  const scenes = data.scenes ?? [data];
  if (!scenes.some((s) => s.scene === "react")) continue;
  const out = [];
  for (const [i, s] of scenes.entries()) {
    try { out.push(s.scene === "react" ? await record(s) : null); } catch (e) {
      if (!print) throw new Error(`${file} ${i + 1}번 장면: ${e.message}`, { cause: e });
      out.push({ error: e.message });
    }
  }
  all[file.replace(/\.json$/, "")] = out;
}
if (!print && !Object.keys(all).length) { console.error(`React 장면이 있는 수업을 찾지 못했어요 → ${only || DIR}`); process.exit(1); }
if (print) fs.writeSync(1, JSON.stringify(all));
else {
  for (const [dir, out] of Object.entries(all)) {
    fs.mkdirSync(path.dirname(path.join(OUT, dir)), { recursive: true });
    // 단계 하나를 한 줄에 써요. 값이 바뀌면 diff에서 어느 단계인지 바로 보여요.
    const text = "[\n" + out.map((s) => (s ? "{\n" + Object.entries(s).map(([k, frames]) => `${JSON.stringify(k)}: [\n${frames.map((f) => JSON.stringify(f)).join(",\n")}\n]`).join(",\n") + "\n}" : "null")).join(",\n") + "\n]\n";
    fs.writeFileSync(path.join(OUT, dir + ".json"), text);
  }
  console.log(`React 장면이 있는 수업 ${Object.keys(all).length}개를 기록했어요`);
}
// React가 켜 둔 타이머(setInterval을 쓰는 강의 코드)가 남아 있을 수 있어서 여기서 끝내요.
process.exit(0);
