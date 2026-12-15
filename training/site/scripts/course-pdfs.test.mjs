import assert from "node:assert/strict";
import { test } from "node:test";
import fs from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { createHash } from "node:crypto";
import { manage } from "./course-pdfs.mjs";

function fixture(t) {
  const base = fs.mkdtempSync(path.join(tmpdir(), "course-pdfs-"));
  t.after(() => fs.rmSync(base, { force:true, recursive:true }));
  const dir = "extras/demo";
  const pdf = path.join(base, dir, "demo-slides.pdf");
  const manifest = path.join(base, "pdf-manifest.json");
  fs.mkdirSync(path.dirname(pdf), {recursive:true});
  fs.writeFileSync(path.join(base, "curriculum.json"), JSON.stringify({
    chapters: [], extras: [{ dir:"demo", slides:"demo-slides.html" }],
  }));
  fs.writeFileSync(manifest,"{}");
  fs.writeFileSync(path.join(base,dir,"demo-slides.html"),"<html>example</html>");
  fs.writeFileSync(pdf, "%PDF-1.7\nexample");
  const env = { CLOUDFLARE_ACCOUNT_ID: "a".repeat(32), CLOUDFLARE_API_TOKEN: "test" };
  const stored = new Map();
  async function request(url, opts) {
    const key = decodeURIComponent(url).match(/\/buckets\/axroadmap-course-pdfs\/objects\/(v[12]\/[0-9a-f]{64}\/demo-slides.pdf)$/)?.[1];
    assert.ok(key, url);
    assert.equal(opts.redirect, "error");
    if (opts.method === "PUT") {
      stored.set(key, opts.body);
      return Response.json({ success:true });
    }
    return stored.has(key) ? new Response(stored.get(key)) : Response.json({ success:false }, { status:404 });
  }
  const html = createHash("sha256").update("<html>example</html>").digest("hex");
  return { base, dir, pdf, manifest, html, stored, opts: {base, request, env, log() {}} };
}

test("Publish after readback, then verify and restore without overwriting edits", async t => {
  const {dir, pdf, manifest, html, opts} = fixture(t);
  await manage("publish",dir,opts);
  assert.deepEqual(JSON.parse(fs.readFileSync(manifest))["extras/demo/demo-slides.pdf"], { htmlSha256: html });
  fs.unlinkSync(pdf);
  await manage("verify",undefined,opts);
  assert.equal(fs.existsSync(pdf), false);
  await manage("restore",dir,opts);
  assert.equal(fs.readFileSync(pdf,"utf8"),"%PDF-1.7\nexample");
  fs.writeFileSync(pdf,"current edits");
  await assert.rejects(manage("restore",dir,opts),/Preserving/);
  assert.equal(fs.readFileSync(pdf,"utf8"),"current edits");
});

test("No manifest edits on missing input, unexpected lesson, error or failed digest", async t => {
  const {dir, manifest, opts} = fixture(t);
  await assert.rejects(manage("publish",undefined,opts), /publish/);
  await assert.rejects(manage("publish","../bad",opts),/Unknown/);
  await assert.rejects(manage("publish",dir,{...opts,request:async()=>new Response(null,{status:403})}),/403/);
  await assert.rejects(manage("publish",dir,{...opts,request:async()=>Response.json({success:true})}),/digest/);
  assert.equal(fs.readFileSync(manifest,"utf8"),"{}");
});

test("Index needs no credentials, and missing lists only v2 PDFs that R2 lacks", async t => {
  const {dir, manifest, html, stored, opts} = fixture(t);
  const lines = [];
  const quiet = {...opts, log: (...a) => lines.push(a.join(" "))};
  await manage("index", dir, {...quiet, env: {}});
  assert.deepEqual(JSON.parse(fs.readFileSync(manifest))["extras/demo/demo-slides.pdf"], { htmlSha256: html });
  await assert.rejects(manage("missing", undefined, {...quiet, env: {}}), /CLOUDFLARE/);
  lines.length = 0;
  await manage("missing", undefined, quiet);
  assert.deepEqual(lines, ["extras/demo demo-slides.pdf"]);
  await manage("publish", dir, quiet);
  assert.equal(stored.size, 1);
  lines.length = 0;
  await manage("missing", undefined, quiet);
  assert.deepEqual(lines, []);
});

test("Legacy v1 entries keep their pinned digest and are left out of missing", async t => {
  const {manifest, html, stored, opts} = fixture(t);
  const body = Buffer.from("%PDF-1.7\nold");
  const pinned = createHash("sha256").update(body).digest("hex");
  fs.writeFileSync(manifest, JSON.stringify({ "extras/demo/demo-slides.pdf": { sha256: pinned, bytes: body.length, htmlSha256: html } }));
  const lines = [];
  await manage("missing", undefined, {...opts, log: (...a) => lines.push(a.join(" "))});
  assert.deepEqual(lines, []);
  stored.set(`v1/${pinned}/demo-slides.pdf`, body);
  await manage("verify", undefined, opts);
  stored.set(`v1/${pinned}/demo-slides.pdf`, Buffer.from("%PDF-1.7\nchanged"));
  await assert.rejects(manage("verify", undefined, opts), /digest/);
});

test("A stale v2 entry stops every R2 action", async t => {
  const {dir, base, manifest, opts} = fixture(t);
  await manage("index", dir, {...opts, env: {}});
  fs.writeFileSync(path.join(base, dir, "demo-slides.html"), "<html>changed</html>");
  await assert.rejects(manage("missing", undefined, opts), /stale/);
  await assert.rejects(manage("verify", undefined, opts), /stale/);
  assert.match(fs.readFileSync(manifest, "utf8"), /htmlSha256/);
});
