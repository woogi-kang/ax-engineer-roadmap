// Only manifest entries select objects. The bucket itself stays private.
export function pdfKey(relativePath, entry) {
  return `v1/${entry.sha256}/${relativePath.split("/").at(-1)}`;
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
  const etag = `"${entry.sha256}"`;
  const size = entry.bytes;
  const headers = { ETag: etag, "Cache-Control": "public, no-cache" };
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
