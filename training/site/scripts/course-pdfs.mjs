// Only 'publish' writes to R2, and only 'publish' and 'index' write the manifest.
// Pages builds and the checks need no cloud credentials.
//
// Manifest entries come in two kinds (see lib/pdf-route.mjs):
//   v1 { sha256, bytes, htmlSha256 }  the PDF's own digest is pinned in git
//   v2 { htmlSha256 }                 the deck HTML's digest is pinned; CI builds and uploads the PDF
import fs from "node:fs";
import { createHash } from "node:crypto";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { pdfKey } from "../lib/pdf-route.mjs";

const root = path.resolve(import.meta.dirname, "../..");
const bucket = "axroadmap-course-pdfs";
const sha = data => createHash("sha256").update(data).digest("hex");
const USAGE = "npm run pdf -- publish <lesson-dir> | index <lesson-dir> | missing [lesson-dir] | verify [lesson-dir] | restore [lesson-dir]";

export async function manage(action, dir, { base = root, request = fetch, env = process.env, log = console.log } = {}) {
  if (!["publish", "index", "missing", "verify", "restore"].includes(action) ||
      (["publish", "index"].includes(action) && !dir)) {
    throw new Error(USAGE);
  }
  const account = env.CLOUDFLARE_ACCOUNT_ID;
  const token = env.CLOUDFLARE_API_TOKEN;
  if (action !== "index" && (!/^[a-f0-9]{32}$/.test(account) || !token)) {
    throw new Error("Set CLOUDFLARE_ACCOUNT_ID and a bucket-scoped CLOUDFLARE_API_TOKEN");
  }
  const catalog = JSON.parse(fs.readFileSync(path.join(base, "curriculum.json")));
  const file = path.join(base, "pdf-manifest.json");
  const manifest = JSON.parse(fs.readFileSync(file));
  const lessons = [...catalog.chapters, ...catalog.extras.map(e => ({ ...e, dir: "extras/" + e.dir }))]
    .filter(item => !dir || item.dir === dir);
  if (!lessons.length || (dir && lessons.length !== 1)) throw new Error("Unknown or duplicate lesson: " + dir);

  const save = () => {
    const tmp = file + "." + process.pid + ".tmp";
    fs.writeFileSync(tmp, JSON.stringify(manifest, null, 2) + "\n", {flag: "wx"});
    fs.renameSync(tmp, file);
  };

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

    if (action === "index") {
      manifest[name] = { htmlSha256 };
      save();
      log("index", name);
      continue;
    }

    let entry = manifest[name];
    let body;
    if (action === "publish") {
      body = fs.readFileSync(local);
      if (body.subarray(0, 5).toString() !== "%PDF-") throw new Error("Not a PDF: " + name);
      entry = { htmlSha256 };
    }
    if (!entry || entry.htmlSha256 !== htmlSha256 ||
        (entry.sha256 !== undefined && !/^[a-f0-9]{64}$/.test(entry.sha256))) {
      throw new Error("Missing or stale entry: " + name);
    }
    const v2 = entry.sha256 === undefined;
    if (action === "missing" && !v2) continue;

    const url = 'https://api.cloudflare.com/client/v4/accounts/' + account +
      '/r2/buckets/' + bucket + '/objects/' + encodeURIComponent(pdfKey(name, entry));
    const headers = { Authorization: "Bearer " + token };
    if (body) {
      const result = await request(url, { method: "PUT", redirect: "error", body,
        headers: { ...headers, "Content-Type": "application/pdf" } });
      if (!result.ok || !(await result.json()).success) throw new Error("R2 PUT " + result.status + ": " + name);
    }
    const response = await request(url, { headers, redirect: "error" });
    if (action === "missing" && response.status === 404) {
      await response.body?.cancel();
      log(item.dir + " " + path.basename(local));
      continue;
    }
    if (!response.ok) throw new Error("R2 GET " + response.status + ": " + name);
    const remote = Buffer.from(await response.arrayBuffer());
    if (action === "missing") continue;
    // v1 pins the PDF digest in git. v2 can only compare with what was just uploaded or kept locally.
    const expected = v2 ? (body ? sha(body) : undefined) : entry.sha256;
    if (remote.subarray(0, 5).toString() !== "%PDF-" ||
        (!v2 && entry.bytes !== remote.length) || (expected && sha(remote) !== expected)) {
      throw new Error("R2 digest mismatch: " + name);
    }
    if (action === "restore") {
      if (!fs.existsSync(local)) fs.writeFileSync(local, remote, {flag: "wx"});
      else if (sha(fs.readFileSync(local)) !== sha(remote)) throw new Error("Preserving local changes: " + name);
    }
    if (action === "publish") {
      manifest[name] = entry;
      save();
    }
    log(action, name, remote.length);
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await manage(process.argv[2], process.argv[3]);
}
