// Only an explicit 'publish' writes to R2. CI and Pages builds need no cloud credentials.
import fs from "node:fs";
import { createHash } from "node:crypto";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { pdfKey } from "../lib/pdf-route.mjs";

const root = path.resolve(import.meta.dirname, "../..");
const bucket = "axroadmap-course-pdfs";
const sha = data => createHash("sha256").update(data).digest("hex");

export async function manage(action, dir, { base = root, request = fetch, env = process.env } = {}) {
  if (!["publish", "verify", "restore"].includes(action) || (action === "publish" && !dir)) {
    throw new Error("npm run pdf -- publish <lesson-dir> | verify [lesson-dir] | restore [lesson-dir]");
  }
  const account = env.CLOUDFLARE_ACCOUNT_ID;
  const token = env.CLOUDFLARE_API_TOKEN;
  if (!/^[a-f0-9]{32}$/.test(account) || !token) {
    throw new Error("Set CLOUDFLARE_ACCOUNT_ID and a bucket-scoped CLOUDFLARE_API_TOKEN");
  }
  const catalog = JSON.parse(fs.readFileSync(path.join(base, "curriculum.json")));
  const file = path.join(base, "pdf-manifest.json");
  const manifest = JSON.parse(fs.readFileSync(file));
  const lessons = [...catalog.chapters, ...catalog.extras.map(e => ({ ...e, dir: "extras/" + e.dir }))]
    .filter(item => !dir || item.dir === dir);
  if (!lessons.length || (dir && lessons.length !== 1)) throw new Error("Unknown or duplicate lesson: " + dir);

  for (const item of lessons) {
    if (!/^(?:extras\/)?[a-z0-9-]+$/.test(item.dir) || !/^[a-z0-9-]+-slides\.html$/.test(item.slides)) {
      throw new Error("Unexpected lesson path: " + item.dir);
    }
    const name = item.dir + "/" + item.slides.replace(/\.html$/, ".pdf");
    const local = path.join(base, name);
    const deck = path.join(base, item.dir, item.slides);
    for (const target of [deck, local]) {
      const real = fs.realpathSync(path.dirname(target));
      if (!real.startsWith(fs.realpathSync(base) + path.sep) || fs.lstatSync(target, {throwIfNoEntry:false})?.isSymbolicLink()) {
        throw new Error("Unexpected file path: " + name);
      }
    }
    const htmlSha256 = sha(fs.readFileSync(deck));
    let entry = manifest[name];
    let body;
    if (action === "publish") {
      body = fs.readFileSync(local);
      if (body.subarray(0, 5).toString() !== "%PDF-") throw new Error("Not a PDF: " + name);
      entry = { sha256: sha(body), bytes: body.length, htmlSha256 };
    }
    if (!entry || !/^[a-f0-9]{64}$/.test(entry.sha256) || entry.htmlSha256 !== htmlSha256) {
      throw new Error("Missing or stale entry: " + name);
    }
    const url = 'https://api.cloudflare.com/client/v4/accounts/' + account +
      '/r2/buckets/' + bucket + '/objects/' + encodeURIComponent(pdfKey(name, entry));
    const headers = { Authorization: "Bearer " + token };
    if (body) {
      const result = await request(url, { method: "PUT", redirect: "error", body,
        headers: { ...headers, "Content-Type": "application/pdf" } });
      if (!result.ok || !(await result.json()).success) throw new Error("R2 PUT " + result.status + ": " + name);
    }
    const response = await request(url, { headers, redirect: "error" });
    if (!response.ok) throw new Error("R2 GET " + response.status + ": " + name);
    const remote = Buffer.from(await response.arrayBuffer());
    if (entry.bytes !== remote.length || sha(remote) !== entry.sha256) throw new Error("R2 digest mismatch: " + name);
    if (action === "restore") {
      if (!fs.existsSync(local)) fs.writeFileSync(local, remote, {flag: "wx"});
      else if (sha(fs.readFileSync(local)) !== entry.sha256) throw new Error("Preserving local changes: " + name);
    }
    if (action === "publish") {
      manifest[name] = entry;
      const tmp = file + "." + process.pid + ".tmp";
      fs.writeFileSync(tmp, JSON.stringify(manifest, null, 2) + "\n", {flag: "wx"});
      fs.renameSync(tmp, file);
    }
    console.log(action, name, entry.bytes);
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await manage(process.argv[2], process.argv[3]);
}
