import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import { validateSchemaValue } from "./check-public-cases.mjs";

const research = new URL("../research/", import.meta.url);
const read = (name) => JSON.parse(fs.readFileSync(new URL(name, research), "utf8"));
const additionsDoc = read("hiring-additions.json");
const additionsSchema = read("hiring-additions.schema.json");
const { as_of, postings, held, excluded, annotations } = additionsDoc;
const additions = [...postings, ...held, ...excluded];
const monthlyLists = fs.readdirSync(new URL("hiring-monthly/", research))
  .filter((file) => /^\d{4}-\d{2}\.json$/.test(file))
  .map((file) => read(`hiring-monthly/${file}`));
const monthly = monthlyLists.flatMap((list) => list.postings);
// 추가 수집분은 as_of 시점의 월간 목록과 겹치지 않게 만들었다. 그 뒤에 만든 월간 목록은 같은 공고를 다시 담을 수 있고, 사이트는 월간 쪽으로 한 번만 보여 준다.
const monthlyAtImport = monthlyLists.filter((list) => list.checked_at <= additionsDoc.as_of).flatMap((list) => list.postings);
const signals = read("hiring-signals.json").postings;
const key = (p) => `${p.platform}:${p.platform_id}`;
const followUps = Object.values(annotations).map((a) => a.follow_up).filter(Boolean);

test("hiring-additions.json conforms to hiring-additions.schema.json", () => {
  assert.deepEqual(validateSchemaValue(additionsDoc, additionsSchema, "hiring-additions"), []);
});

test("each monthly and signal overlap has one matching alias", () => {
  const known = new Set([...monthly, ...signals].map((p) => p.id));
  for (const id of Object.keys(annotations)) assert.ok(known.has(id), id);
  const signalsByKey = new Map(signals.map((p) => [p.canonical_job_id, p.id]));
  const expected = monthly.filter((p) => signalsByKey.has(key(p))).map((p) => [p.id, signalsByKey.get(key(p))]);
  const aliases = Object.entries(annotations).filter(([, a]) => a.signal_id).map(([id, a]) => [id, a.signal_id]);
  assert.deepEqual(new Map(aliases), new Map(expected));
});

test("new, held and excluded IDs and primary links are unique across registries", () => {
  const ids = new Set([...monthlyAtImport.flatMap((p) => [p.id, key(p)]), ...signals.flatMap((p) => [p.id, p.canonical_job_id])]);
  const urls = new Set([...monthlyAtImport.map((p) => p.url ?? p.original_url), ...signals.flatMap((p) => p.sources.map((s) => s.url))]);
  for (const p of [...additions, ...followUps]) {
    assert.match(p.id, /^\S+:\S+$/);
    assert.ok(!ids.has(p.id), p.id);
    ids.add(p.id);
    assert.match(p.checked_at, /^\d{4}-\d{2}-\d{2}$/);
    assert.ok(p.checked_at <= as_of && (!p.published_at || p.published_at <= p.checked_at), p.id);
    if (p.url) {
      assert.ok(!urls.has(p.url), p.id);
      urls.add(p.url);
    }
    // The CSV also uses "i:<digits>" as a non-link cross-reference.
    const sources = (p.cross_sources ?? []).filter((source) => !/^i:\d+$/.test(source));
    if (p.url !== undefined) sources.push(p.url);
    for (const source of sources) {
      const url = new URL(source);
      assert.ok(url.protocol === "https:" && !url.username && !url.password, p.id);
    }
  }
});

test("a public listing alone does not establish an application route", () => {
  for (const p of postings) {
    assert.ok(["application", "unknown", "closed"].includes(p.status), p.id);
    assert.ok(["ax", "ai-agent", "fde", "other"].includes(p.role_type), p.id);
    assert.ok(p.evidence !== "보류" && p.relevance !== "보류" && !p.note?.includes("미채택"), p.id);
    if (p.status === "application") assert.match(p.evidence, /(지원(하기)?|접수|Apply).*?(표시|버튼|경로|링크|폼|노출)/, p.id);
    if (p.status === "closed") assert.match(p.evidence, /마감$|마감 확인|마감된 공고|Application closed/, p.id);
  }
  for (const p of [...held, ...excluded]) assert.ok(!p.status && p.note, p.id);
});

test("2026-12-14 import preserves the supplied decisions and channel-specific deadlines", () => {
  const counts = [postings, held, excluded].map((rows) => rows.filter((p) => p.checked_at <= "2026-12-14").length);
  assert.deepEqual(counts, [85, 27, 1]);
  assert.ok(held.some((p) => p.id === "linkedin:4495135527"));
  assert.ok(excluded.some((p) => p.id === "jumpit:54556241"));
  const status = (id) => postings.find((p) => p.id === id)?.status;
  assert.equal(status("jobkorea:50525976"), "unknown");
  assert.equal(status("jobkorea:50502661"), "unknown");
  assert.equal(status("jobkorea:50389457"), "closed");
  assert.equal(monthly.find((p) => p.id === "M2611-103").deadline, "2027-01-17");
  assert.equal(annotations["M2611-103"].follow_up.deadline, "채용 시");
  assert.equal(monthly.find((p) => p.id === "M2610-096").url, null);
});

test("2026-12-18 import adds 295 deduplicated postings", () => {
  assert.equal(as_of, "2026-12-18");
  assert.equal(postings.length, 380);
  assert.equal(postings.filter((p) => p.checked_at === "2026-12-18").length, 295);
});
