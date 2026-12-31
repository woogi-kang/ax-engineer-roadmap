import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";

const read = (name) => JSON.parse(fs.readFileSync(new URL(`../research/${name}`, import.meta.url), "utf8"));
const doc = read("hiring-insights.json");
const rows = doc.postings;
const additions = new Map(read("hiring-additions.json").postings.map((p) => [p.id, p]));
const signals = new Map(read("hiring-signals.json").postings.map((p) => [p.id, p]));
const count = (list, f) => list.filter(f).length;
const any = (row, keys) => keys.some((k) => row.required.includes(k));

test("every classified posting is a known domestic record and appears once", () => {
  assert.equal(new Set(rows.map((r) => r.id)).size, rows.length);
  for (const r of rows) {
    const source = additions.get(r.id) ?? signals.get(r.id);
    assert.ok(source, r.id);
    if (source.role_type) assert.equal(r.role, source.role_type, r.id);
    if ((source.status ?? source.availability) === "closed") assert.equal(r.closed, true, r.id);
  }
});

test("labels come from the documented vocabularies", () => {
  for (const r of rows) {
    assert.match(r.read_at, /^\d{4}-\d{2}-\d{2}$/);
    assert.ok(r.read_at <= doc.classified_at, r.id);
    assert.ok(["ax", "ai-agent", "fde", "other"].includes(r.role), r.id);
    assert.ok(r.work === null || r.work in doc.work_types, r.id);
    assert.ok(r.newcomer === null || r.newcomer in doc.newcomer_gates, r.id);
    // 담당 업무를 읽지 못한 공고는 하는 일과 duties가 함께 비어 있어요
    assert.equal(r.duties === null, r.work === null, r.id);
    for (const list of [r.required, r.duties ?? []]) {
      assert.equal(new Set(list).size, list.length, r.id);
      for (const k of list) assert.ok(k in doc.competencies, `${r.id}: ${k}`);
    }
  }
});

// 채용 현황의 문장("절반 가까이", "대부분", "열 건 중 여섯 건", "가장 많이")은 이 숫자를 보고 썼어요.
// 분류를 고쳐 여기서 실패하면 training/site/lib/hiring-insights.ts의 문장도 함께 고쳐요.
test("the counts behind the five findings on the jobs page", () => {
  assert.equal(rows.length, 206);

  const fde = rows.filter((r) => r.role === "fde" && r.work);
  assert.deepEqual([count(fde, (r) => r.work === "customer"), fde.length], [21, 45]);

  const ai = rows.filter((r) => any(r, ["llm", "agent"]));
  assert.deepEqual([count(ai, (r) => any(r, ["frontend", "backend", "sql", "operations", "cloud"])), ai.length], [84, 101]);

  const evaluating = rows.filter((r) => r.duties?.includes("evaluation"));
  assert.deepEqual([count(evaluating, (r) => !r.required.includes("evaluation")), evaluating.length], [42, 75]);

  const newcomers = rows.filter((r) => r.newcomer);
  assert.deepEqual([count(newcomers, (r) => r.newcomer === "open"), newcomers.length], [26, 43]);

  const apps = rows.filter((r) => ["customer", "internal", "product"].includes(r.work) && r.required.length);
  const base = ["python", "frontend", "backend", "sql", "llm", "agent", "ai-coding"];
  const fit = (own) => count(apps, (r) => r.required.filter((k) => own.includes(k)).length / r.required.length >= 0.75);
  const gains = Object.keys(doc.competencies).filter((k) => !base.includes(k)).map((k) => [k, fit([...base, k])]).sort((a, b) => b[1] - a[1]);
  assert.deepEqual([apps.length, fit(base), ...gains[0]], [111, 26, "operations", 48]);
  assert.ok(gains[0][1] > gains[1][1]);
});
