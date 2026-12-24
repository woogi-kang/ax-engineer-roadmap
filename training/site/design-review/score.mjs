// 평가자 답을 합쳐요: node design-review/score.mjs <폴더> [지난 폴더]
import fs from "node:fs"; import path from "node:path";
const [dir, prev] = process.argv.slice(2);
const load = (d) => fs.readdirSync(path.join(d, "scores")).filter((f) => f.endsWith(".json")).map((f) => JSON.parse(fs.readFileSync(path.join(d, "scores", f), "utf8")));
const merge = (rs) => { const o = {}; for (const r of rs) for (const [p, v] of Object.entries(r.pages)) { const e = (o[p] ??= { by: {}, issues: [] }); e.by[r.role] = v.score; for (const i of v.issues ?? []) e.issues.push({ ...i, role: r.role }); } return o; };
const avg = (a) => a.reduce((x, y) => x + y, 0) / a.length;
const rs = load(dir), now = merge(rs), old = prev ? merge(load(prev)) : {}, roles = rs.map((r) => r.role).sort();
const rows = Object.entries(now).map(([p, v]) => ({ p, v, min: Math.min(...Object.values(v.by)), avg: avg(Object.values(v.by)) })).sort((a, b) => a.min - b.min || a.avg - b.avg);
console.log("화면".padEnd(42), roles.join(" "), "최저 평균");
for (const { p, v, min, avg: a } of rows) console.log(p.padEnd(44), roles.map((r) => String(v.by[r] ?? "-").padStart(r.length)).join(" "), String(min).padStart(4), a.toFixed(1), old[p] ? `(${(a - avg(Object.values(old[p].by))).toFixed(1)})` : "", v.issues.some((i) => i.level === "block") ? "막힘" : "");
for (const r of rs) console.log(`${r.role}: 평균 ${avg(Object.values(r.pages).map((x) => x.score)).toFixed(2)}`);
const pass = rows.filter((r) => r.min >= 8 && !r.v.issues.some((i) => i.level === "block")).length;
console.log(`전체 평균 ${avg(rows.map((r) => r.avg)).toFixed(2)}, 통과 ${pass}/${rows.length}`);
