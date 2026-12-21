// Runs every tools/samples/*.js as ~/js-basics/main.js with `node main.js` in a terminal (script gives a TTY, so
// Node colors values the way the class terminal does) and saves the output with its ANSI colors to out/node.json.
// Usage: node tools/run_node.js /path/to/node   (the deck used Node.js v26.15.0)
const { execFileSync } = require("child_process");
const fs = require("fs");
const path = require("path");
const NODE = process.argv[2] || "node";
const DIR = "/Users/haneul/js-basics";
const here = __dirname;
fs.mkdirSync(DIR, { recursive: true });
fs.mkdirSync(path.join(here, "out"), { recursive: true });
const res = { node: execFileSync(NODE, ["-v"]).toString().trim(), runs: {} };
for (const f of fs.readdirSync(path.join(here, "samples")).filter((x) => x.endsWith(".js")).sort()) {
  const code = fs.readFileSync(path.join(here, "samples", f), "utf8");
  fs.writeFileSync(path.join(DIR, "main.js"), code);
  const bin = path.dirname(NODE);
  const t0 = Date.now();
  let out, exit = 0;
  try {
    out = execFileSync("script", ["-qec", "node main.js", "/dev/null"], { cwd: DIR, env: { ...process.env, PATH: bin + ":" + process.env.PATH, HOME: "/Users/haneul", COLUMNS: "100" } }).toString();
  } catch (e) {
    out = e.stdout.toString();
    exit = e.status;
  }
  res.runs[f.replace(".js", "")] = { code, out: out.replace(/\r/g, ""), exit, ms: Date.now() - t0 };
  console.log("==", f, "exit", exit);
  console.log(out.replace(/\r/g, ""));
}
fs.writeFileSync(path.join(here, "out", "node.json"), JSON.stringify(res, null, 1));
