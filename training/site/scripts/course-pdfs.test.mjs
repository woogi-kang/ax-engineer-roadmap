import assert from "node:assert/strict";
import { test } from "node:test";
import fs from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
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
  let stored;
  async function request(url, opts) {
    assert.match(decodeURIComponent(url), /\/buckets\/axroadmap-course-pdfs\/objects\/v1\/[0-9a-f]{64}\/demo-slides.pdf$/);
    assert.equal(opts.redirect, "error");
    if (opts.method === "PUT") {
      stored = opts.body;
      return Response.json({ success:true });
    }
    return new Response(stored);
  }
  return { base, dir, pdf, manifest, opts: {base, request, env} };
}

test("Publish after readback, then verify and restore without overwriting edits", async t => {
  const {dir, pdf, manifest, opts} = fixture(t);
  await manage("publish",dir,opts);
  assert.equal(JSON.parse(fs.readFileSync(manifest))["extras/demo/demo-slides.pdf"].bytes, fs.statSync(pdf).size);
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
