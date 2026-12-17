// 가장 작은 예제(tools/practice의 두 스크립트)를 실제로 돌리고, 줄마다 찍힌 시각을 남겨요.
// 실행: node tools120/capture/mini.mjs  (작업 폴더 r120에서, 에뮬레이터가 켜진 채로)
// 수업 코드의 포트 8080을 이 작업 폴더의 8380으로 바꾼 복사본을 tmp120/에 두고 돌려요.
import { spawn, execFileSync, execFile } from "node:child_process";
import { promisify } from "node:util";
const run = promisify(execFile);
import fs from "node:fs";
const HERE = new URL(".", import.meta.url).pathname;
const CAP = "/home/claude/w/cap120/t/";
fs.mkdirSync("tmp120", { recursive: true });
for (const f of ["listen-menu.mjs", "change-price.mjs"]) {
  fs.writeFileSync("tmp120/" + f, fs.readFileSync(HERE + "../practice/" + f, "utf8").replace('"127.0.0.1", 8080', '"127.0.0.1", 8380'));
}
const t0 = Date.now();
const lines = [];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const lis = spawn("node", ["tmp120/listen-menu.mjs"]);
lis.stdout.on("data", (d) => d.toString().split("\n").filter(Boolean).forEach((l) => lines.push({ at: Date.now() - t0, l })));
lis.stderr.on("data", (d) => lines.push({ at: Date.now() - t0, l: "ERR " + d }));
while (!lines.length) await sleep(50);
await sleep(1500);
const changes = [];
for (const price of [4800, 5000, 5200]) {
  const s = Date.now() - t0;
  const r = await run("node", ["--env-file=.env.local", "tmp120/change-price.mjs", "1", String(price)], { encoding: "utf8" });
  changes.push({ start: s, end: Date.now() - t0, price, out: r.stdout.trim(), err: r.stderr.trim() });
  await sleep(2500);
}
await sleep(2000);
lis.kill("SIGINT");
execFileSync("node", ["--env-file=.env.local", "tmp120/change-price.mjs", "1", "4500"]);
fs.writeFileSync(CAP + "mini.json", JSON.stringify({ lines, changes }, null, 1));
console.log(JSON.stringify({ lines, changes }, null, 1));
process.exit(0);
