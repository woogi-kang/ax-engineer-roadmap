// 자바스크립트 실습 칸 실행 코어. 브라우저 워커(js-worker.mjs)와 자동 대조(practice-check.mjs)가 같이 써요.
const MAX_LINES = 3000;
const TAIL_MS = 10_000; // 마지막 줄까지 실행한 뒤 남은 타이머를 기다리는 시간. 끝나지 않는 setInterval은 여기서 멈춰요.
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

/** 칸에 넘길 타이머예요. 어떤 타이머가 남았는지 적어 두고, 콜백에서 난 오류는 onError로 보내요. */
function trackTimers(onError) {
  const left = new Set();
  const wrap = (start, once) => (fn, ms, ...args) => {
    if (typeof fn !== "function") return start(fn, ms);
    const id = start(() => {
      if (once) left.delete(id);
      try {
        fn(...args);
      } catch (err) {
        onError(err);
      }
    }, ms);
    left.add(id);
    return id;
  };
  const clear = (id) => {
    left.delete(id);
    clearTimeout(id);
  };
  return { left, clear, setTimeout: wrap(setTimeout, true), setInterval: wrap(setInterval, false) };
}

/** 받지 않은 Promise 실패를 받아요. 돌려주는 함수를 부르면 그만 받아요. */
function onUnhandled(onError) {
  const node = globalThis.process?.versions?.node ? globalThis.process : null;
  const listen = node ? onError : (e) => {
    e.preventDefault();
    onError(e.reason);
  };
  if (node) node.on("unhandledRejection", listen);
  else globalThis.addEventListener("unhandledrejection", listen);
  return () => (node ? node.off("unhandledRejection", listen) : globalThis.removeEventListener("unhandledrejection", listen));
}

export function makeJs({ tailMs = TAIL_MS } = {}) {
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
      // 타이머 콜백의 오류와 받지 않은 실패는 Node.js처럼 그 자리에서 실행을 끝내요.
      let crash;
      const crashed = new Promise((_, reject) => {
        crash = reject;
      });
      crashed.catch(() => {});
      const timers = trackTimers(crash);
      const unlisten = onUnhandled(crash);
      try {
        const fn = new AsyncFunction("console", "__enableCapture", "setTimeout", "setInterval", "clearTimeout", "clearInterval", source);
        const main = fn(fakeConsole, () => {
          capture = true;
        }, timers.setTimeout, timers.setInterval, timers.clear, timers.clear);
        await Promise.race([main, crashed]);
        const until = performance.now() + tailMs;
        do {
          await Promise.race([new Promise((resolve) => setTimeout(resolve, 5)), crashed]);
        } while (timers.left.size && performance.now() < until);
        if (timers.left.size) emit(`(${tailMs / 1000}초가 지나서 남은 타이머를 멈췄어요)`);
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
        timers.left.forEach(timers.clear);
        unlisten();
      }

      return { out: lines, status, ms: Math.round(performance.now() - t0) };
    },
  };
}
