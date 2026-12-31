import assert from "node:assert/strict";
import { test } from "node:test";
import { servePdf } from "../lib/pdf-route.mjs";

const file = "extras/demo/demo-slides.pdf";
const data = "%PDF-12345";
const sha256 = "a".repeat(64);
const manifest = { [file]: { sha256, bytes: data.length } };
const bucket = {
  async head(key) {
    assert.equal(key, `v1/${sha256}/demo-slides.pdf`);
    return { size: data.length };
  },
  async get(key, { range } = {}) {
    const body = range ? data.slice(range.offset, range.offset + range.length) : data;
    return { ...await this.head(key), body: new Response(body).body };
  },
};

function send({ path = file, method, headers, storage = bucket, list = manifest } = {}) {
  const request = new Request("https://example.org/decks/" + path, { method, headers });
  return servePdf({
    request,
    env: { COURSE_PDFS: storage },
    next: () => new Response("static"),
  }, list);
}

test("serve the listed PDF inline and leave static assets alone", async () => {
  const res = await send({ path: file + "?download=1" });
  assert.equal(res.status, 200);
  assert.equal(res.headers.get("Content-Type"), "application/pdf");
  assert.equal(res.headers.get("Content-Disposition"), 'inline; filename="demo-slides.pdf"');
  assert.equal(res.headers.get("ETag"), `"${sha256}"`);
  assert.equal(res.headers.get("X-Robots-Tag"), "noindex, follow");
  assert.equal(await res.text(), data);
  assert.equal(await (await send({ path: "demo.html", storage: null })).text(), "static");
});

test("HEAD requests and conditional requests avoid downloading the object", async () => {
  const res = await send({ method: "HEAD", storage: { head: bucket.head }, headers: { Range: "bytes=0-4" } });
  assert.equal(res.status, 200);
  assert.equal(res.body, null);
  assert.equal(res.headers.get("Content-Length"), "10");
  assert.equal((await send({ storage: {}, headers: { "If-None-Match": `W/"${sha256}"` } })).status, 304);
});

test("stream bounded, open-ended and suffix ranges with correct response lengths", async () => {
  for (const [value, span, body] of [
    ["0-3", "0-3", "%PDF"], ["7-", "7-9", "345"], ["-2", "8-9", "45"], ["9-50", "9-9", "5"],
  ]) {
    const res = await send({ headers: { Range: "bytes=" + value } });
    assert.equal(res.status, 206);
    assert.equal(res.headers.get("Content-Range"), `bytes ${span}/10`);
    assert.equal(res.headers.get("Content-Length"), String(body.length));
    assert.equal(await res.text(), body);
  }
  const invalid = await send({ headers: { Range: "bytes=10-" } });
  assert.equal(invalid.status, 416);
  assert.equal(invalid.headers.get("Content-Range"), "bytes */10");
  for (const headers of [{ Range: "bytes=0-3", "If-Range": '"old"' }, { Range: "bytes=0-1,6-8" }]) {
    assert.equal(await (await send({ headers })).text(), data);
  }
});

test("unlisted PDFs, writes and storage errors never fall through to the static site", async () => {
  assert.equal((await send({ path: "other/demo-slides.pdf" })).status, 404);
  assert.equal((await send({ method: "PUT" })).status, 405);
  assert.equal((await send({ storage: null })).status, 503);
  for (const get of [() => null, () => ({ size: 1, body: new Response("a").body }), () => { throw Error("R2"); }]) {
    const res = await send({ storage: { get } });
    assert.equal(res.status, 502);
    assert.equal(res.headers.get("Cache-Control"), "no-store");
  }
});

test("v2 entries find the PDF by the deck HTML digest and read its size from R2", async () => {
  const htmlSha256 = "b".repeat(64);
  const list = { [file]: { htmlSha256 } };
  const v2 = {
    async head(key) {
      assert.equal(key, `v2/${htmlSha256}/demo-slides.pdf`);
      return { size: data.length };
    },
    async get(key, { range } = {}) {
      const body = range ? data.slice(range.offset, range.offset + range.length) : data;
      return { ...await this.head(key), body: new Response(body).body };
    },
  };
  const res = await send({ list, storage: v2 });
  assert.equal(res.status, 200);
  assert.equal(res.headers.get("ETag"), `"v2-${htmlSha256}"`);
  assert.equal(res.headers.get("Content-Length"), "10");
  assert.equal(await res.text(), data);
  const part = await send({ list, storage: v2, headers: { Range: "bytes=-2" } });
  assert.equal(part.headers.get("Content-Range"), "bytes 8-9/10");
  assert.equal(await part.text(), "45");
  // Not uploaded yet: CI publishes v2 PDFs after the merge.
  const absent = await send({ list, storage: { head: async () => null } });
  assert.equal(absent.status, 404);
  assert.equal(absent.headers.get("Cache-Control"), "no-store");
  assert.equal((await send({ list, storage: { head: async () => { throw Error("R2"); } } })).status, 502);
});
