// 자바스크립트 실습 칸 실행 코어. 브라우저 워커(js-worker.mjs)와 자동 대조(practice-check.mjs)가 같이 써요.
const MAX_LINES = 3000;
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;

/** 값을 Node.js/브라우저 콘솔과 비슷한 문자열로 바꿔요. */
export function formatValue(v, seen = new WeakSet(), depth = 0) {
  if (v === null) return "null";
  if (v === undefined) return "undefined";
  const t = typeof v;
  if (t === "string") return depth === 0 ? v : `'${v}'`;
  if (t === "number") return Object.is(v, -0) ? "-0" : String(v);
  if (t === "boolean" || t === "bigint") return t === "bigint" ? `${v}n` : String(v);
  if (t === "symbol") return String(v);
  if (t === "function") return `[Function: ${v.name || "anonymous"}]`;
  if (v instanceof Error) return `${v.name}: ${v.message}`;
  if (v instanceof Date) return Number.isNaN(v.getTime()) ? "Invalid Date" : v.toISOString();
  if (v instanceof RegExp) return String(v);
  if (seen.has(v)) return "[Circular]";
  if (depth > 4) return Array.isArray(v) ? "[Array]" : "[Object]";
  seen.add(v);
  try {
    if (Array.isArray(v)) {
      if (v.length === 0) return "[]";
      const items = v.map((x) => formatValue(x, seen, depth + 1));
      return `[ ${items.join(", ")} ]`;
    }
    if (v instanceof Set) {
      const items = [...v].map((x) => formatValue(x, seen, depth + 1));
      return items.length ? `Set(${v.size}) { ${items.join(", ")} }` : "Set(0) {}";
    }
    if (v instanceof Map) {
      const items = [...v.entries()].map(([k, val]) => `${formatValue(k, seen, depth + 1)} => ${formatValue(val, seen, depth + 1)}`);
      return items.length ? `Map(${v.size}) { ${items.join(", ")} }` : "Map(0) {}";
    }
    const keys = Object.keys(v);
    if (keys.length === 0) return "{}";
    const pairs = keys.map((k) => `${/^[A-Za-z_$][\w$]*$/.test(k) ? k : `'${k}'`}: ${formatValue(v[k], seen, depth + 1)}`);
    return `{ ${pairs.join(", ")} }`;
  } finally {
    seen.delete(v);
  }
}

function formatArgs(args) {
  return args.map((a) => formatValue(a, new WeakSet(), 0)).join(" ");
}

export function makeJs() {
  return {
    async run(cell, onChunk) {
      const t0 = performance.now();
      const lines = [];
      let capture = false;
      let stopped = false;

      const emit = (text) => {
        if (!capture || stopped) return;
        const parts = String(text).split("\n");
        for (const p of parts) {
          if (lines.length >= MAX_LINES) {
            stopped = true;
            throw new Error("__JS_OUTPUT_LIMIT__");
          }
          lines.push(p);
          onChunk?.(p + "\n");
        }
      };

      const fakeConsole = {
        log: (...args) => emit(formatArgs(args)),
        info: (...args) => emit(formatArgs(args)),
        warn: (...args) => emit(formatArgs(args)),
        error: (...args) => emit(formatArgs(args)),
        dir: (v) => emit(formatValue(v, new WeakSet(), 1)),
        clear: () => {},
      };

      const prelude = (cell.prelude ?? []).filter(Boolean);
      const bodyParts = [];
      if (prelude.length) {
        bodyParts.push(prelude.join("\n;\n"));
      }
      bodyParts.push("__enableCapture();");
      bodyParts.push(cell.code ?? "");
      const source = `"use strict";\n${bodyParts.join("\n")}`;

      let status = "ok";
      try {
        const fn = new AsyncFunction("console", "__enableCapture", source);
        await fn(fakeConsole, () => {
          capture = true;
        });
      } catch (err) {
        if (err && err.message === "__JS_OUTPUT_LIMIT__") {
          status = "long";
        } else {
          capture = true;
          status = "err";
          const name = err && err.name ? err.name : "Error";
          const msg = err && err.message !== undefined ? err.message : String(err);
          const line = msg ? `${name}: ${msg}` : name;
          lines.push(line);
          onChunk?.(line + "\n");
        }
      } finally {
        stopped = true;
      }

      return { out: lines, status, ms: Math.round(performance.now() - t0) };
    },
  };
}
