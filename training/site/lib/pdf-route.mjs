// Only manifest entries select objects. The bucket itself stays private.
// v1 entries pin the PDF's own SHA-256 and size. v2 entries pin the deck HTML's SHA-256,
// so CI can build and upload the PDF after merge without writing the manifest back.
export function pdfKey(relativePath, entry) {
  const file = relativePath.split("/").at(-1);
  return entry.sha256 ? `v1/${entry.sha256}/${file}` : `v2/${entry.htmlSha256}/${file}`;
}

function error(status, headers = {}) {
  return new Response(null, { status, headers: { "Cache-Control": "no-store", ...headers } });
}

// Ignore unsupported units and multipart requests. PDF readers use single byte ranges.
function byteRange(value, size) {
  const match = /^bytes=(\d*)-(\d*)$/i.exec(value);
  if (!match || !(match[1] || match[2])) return undefined;
  const start = match[1] ? Number(match[1]) : Math.max(0, size - Number(match[2]));
  const end = match[1] && match[2] ? Math.min(size - 1, Number(match[2])) : size - 1;
  if (start > end) return null;
  return { offset: start, length: end - start + 1 };
}

export async function servePdf(context, manifest) {
  const { request, env } = context;
  const path = new URL(request.url).pathname;
  if (!/\.pdf$/i.test(path)) return context.next();
  const name = path.slice("/decks/".length);
  if (!path.startsWith("/decks/") || !Object.hasOwn(manifest, name)) return error(404);
  const head = request.method === "HEAD";
  if (!head && request.method !== "GET") return error(405, { Allow: "GET, HEAD" });
  const bucket = env.COURSE_PDFS;
  if (!bucket) return error(503);

  const entry = manifest[name];
  const key = pdfKey(name, entry);
  const etag = `"${entry.sha256 ?? "v2-" + entry.htmlSha256}"`;
  let size = entry.bytes;
  if (!entry.sha256) {
    // A v2 PDF is uploaded by CI after the deploy, so it may not be there yet.
    let meta;
    try {
      meta = await bucket.head(key);
    } catch {
      return error(502);
    }
    if (!meta) return error(404);
    size = meta.size;
  }
  // _headers는 Functions 응답에 붙지 않아요. 슬라이드 HTML처럼 PDF도 검색 결과에서는 강의 화면에 양보해요.
  const headers = { ETag: etag, "Cache-Control": "public, no-cache", "X-Robots-Tag": "noindex, follow" };
  const validators = request.headers.get("If-None-Match")?.split(",") ?? [];
  if (validators.some(value => ["*", etag].includes(value.trim().replace(/^W\//, "")))) {
    return new Response(null, { status: 304, headers });
  }
  const ifRange = request.headers.get("If-Range");
  const range = !head && (!ifRange || ifRange === etag)
    ? byteRange(request.headers.get("Range"), size) : undefined;
  if (range === null) return error(416, { "Content-Range": `bytes */${size}` });

  let object;
  try {
    object = head ? await bucket.head(key) : await bucket.get(key, range ? { range } : undefined);
  } catch {
    return error(502);
  }
  if (!object || object.size !== size || (!head && !object.body)) {
    await object?.body?.cancel();
    return error(502);
  }
  if (range) headers["Content-Range"] = `bytes ${range.offset}-${range.offset + range.length - 1}/${size}`;
  return new Response(head ? null : object.body, {
    status: range ? 206 : 200,
    headers: {
      ...headers,
      "Accept-Ranges": "bytes",
      "Content-Type": "application/pdf",
      "Content-Disposition": `inline; filename="${name.split("/").at(-1)}"`,
      "Content-Length": String(range?.length ?? size),
      "X-Content-Type-Options": "nosniff",
    },
  });
}
