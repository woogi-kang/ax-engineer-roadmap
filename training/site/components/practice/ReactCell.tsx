"use client";

import { useEffect, useId, useRef, useState } from "react";
import { Play, RotateCcw, Presentation } from "lucide-react";
import { transform } from "sucrase";
import Editor from "./Editor";

export type ReactView = { id: string; page?: number; title?: string; goal?: string; code: string };

let runtimePromise: Promise<string> | null = null;
function loadRuntime() {
  if (!runtimePromise) {
    runtimePromise = fetch("/engines/react-runtime.js", { signal: AbortSignal.timeout(30_000) })
      .then((r) => {
        if (!r.ok) throw new Error("React 실행 런타임을 받지 못했어요.");
        return r.text();
      })
      .catch((err) => {
        runtimePromise = null;
        throw err;
      });
  }
  return runtimePromise;
}

/** 학습 코드의 import/export 문을 브라우저 샌드박스 실행에 맞게 정리해요. */
function prepareSource(raw: string) {
  return raw
    .replace(/^\s*import\s+[\s\S]*?from\s+["'][^"']+["'];?\s*$/gm, "")
    .replace(/^\s*import\s+["'][^"']+["'];?\s*$/gm, "")
    .replace(/^\s*export\s+default\s+/gm, "")
    .replace(/^\s*export\s+(?=(?:async\s+)?(?:function|const|let|var|class|interface|type)\b)/gm, "");
}

function compileUserCode(raw: string): { ok: true; js: string; hasApp: boolean } | { ok: false; error: string } {
  try {
    const cleaned = prepareSource(raw);
    const hasApp = /\b(?:function|const|let|class)\s+App\b/.test(cleaned);
    const { code } = transform(cleaned, { transforms: ["typescript", "jsx"], jsxRuntime: "classic" });
    return { ok: true, js: code, hasApp };
  } catch (err) {
    return { ok: false, error: err instanceof Error ? err.message : String(err) };
  }
}

function escapeScript(js: string) {
  return js.replace(/<\/script/gi, "<\\/script");
}

const MINI_UTILS = `
body{font-family:system-ui,-apple-system,sans-serif;margin:12px;overflow-wrap:anywhere;line-height:1.5;color:#111827}
button,input,select,textarea{font:inherit}
.flex{display:flex}.inline-flex{display:inline-flex}.grid{display:grid}.block{display:block}.hidden{display:none}
.flex-col{flex-direction:column}.flex-wrap{flex-wrap:wrap}.items-center{align-items:center}.justify-between{justify-content:space-between}.justify-center{justify-content:center}
.gap-1{gap:4px}.gap-2{gap:8px}.gap-3{gap:12px}.gap-4{gap:16px}
.p-2{padding:8px}.p-3{padding:12px}.p-4{padding:16px}.p-6{padding:24px}.px-2{padding-left:8px;padding-right:8px}.px-3{padding-left:12px;padding-right:12px}.px-4{padding-left:16px;padding-right:16px}.py-1{padding-top:4px;padding-bottom:4px}.py-2{padding-top:8px;padding-bottom:8px}
.m-2{margin:8px}.mt-2{margin-top:8px}.mt-3{margin-top:12px}.mt-4{margin-top:16px}.mb-2{margin-bottom:8px}.mb-3{margin-bottom:12px}.mb-4{margin-bottom:16px}.mx-auto{margin-left:auto;margin-right:auto}
.w-full{width:100%}.max-w-md{max-width:448px}.max-w-lg{max-width:512px}
.text-xs{font-size:12px}.text-sm{font-size:14px}.text-base{font-size:16px}.text-lg{font-size:18px}.text-xl{font-size:20px}.text-2xl{font-size:24px}
.font-medium{font-weight:500}.font-semibold{font-weight:600}.font-bold{font-weight:700}.line-through{text-decoration:line-through}
.text-white{color:#fff}.text-gray-500{color:#6b7280}.text-gray-600{color:#4b5563}.text-gray-700{color:#374151}.text-gray-900{color:#111827}
.text-blue-600{color:#2563eb}.text-red-600{color:#dc2626}.text-green-600{color:#16a34a}.text-amber-600{color:#d97706}
.bg-white{background:#fff}.bg-gray-50{background:#f9fafb}.bg-gray-100{background:#f3f4f6}.bg-gray-200{background:#e5e7eb}
.bg-blue-50{background:#eff6ff}.bg-blue-500{background:#3b82f6}.bg-blue-600{background:#2563eb}
.bg-green-50{background:#f0fdf4}.bg-green-600{background:#16a34a}.bg-red-50{background:#fef2f2}.bg-red-500{background:#ef4444}.bg-amber-50{background:#fffbeb}
.border{border:1px solid #d1d5db}.border-gray-200{border-color:#e5e7eb}.border-blue-500{border-color:#3b82f6}.border-red-300{border-color:#fca5a5}
.rounded{border-radius:6px}.rounded-lg{border-radius:10px}.rounded-full{border-radius:9999px}
.shadow{box-shadow:0 1px 3px rgba(0,0,0,.1)}.cursor-pointer{cursor:pointer}
`;

// allow-forms가 없으면 submit 이벤트와 입력 검사 말풍선까지 막혀요. 바깥 주소로 보내는 폼은 아래 CSP의 form-action 'none'이 막아요.
function buildDoc(runtimeJs: string, userJs: string, hasApp: boolean, channel: string) {
  const safeChannel = JSON.stringify(channel);
  const bridge = `
(function(){
  var ch = ${safeChannel};
  function fmt(v){
    if (v === null) return "null";
    if (v === undefined) return "undefined";
    if (typeof v === "string") return v;
    try { return JSON.stringify(v); } catch(e) { return String(v); }
  }
  function send(kind, args){
    try { parent.postMessage({ ch: ch, kind: kind, text: Array.prototype.map.call(args, fmt).join(" ") }, "*"); } catch(e) {}
  }
  ["log","info","warn","error"].forEach(function(k){
    var orig = console[k];
    console[k] = function(){ send(k === "error" ? "err" : "log", arguments); if (orig) orig.apply(console, arguments); };
  });
  window.addEventListener("error", function(ev){
    send("err", [ev.message || "Error"]);
  });
  window.addEventListener("unhandledrejection", function(ev){
    var r = ev.reason;
    send("err", [r && r.message ? (r.name ? r.name + ": " + r.message : r.message) : String(r || "Unhandled rejection")]);
  });
  // allow-same-origin이 없는 프레임에서는 localStorage 접근이 막히므로 메모리 저장소를 제공해요.
  try { window.localStorage.getItem("__t"); } catch(e) {
    var store = Object.create(null);
    var mem = {
      getItem: function(k){ return Object.prototype.hasOwnProperty.call(store, k) ? store[k] : null; },
      setItem: function(k, v){ store[String(k)] = String(v); },
      removeItem: function(k){ delete store[String(k)]; },
      clear: function(){ store = Object.create(null); },
      key: function(i){ return Object.keys(store)[i] ?? null; },
      get length(){ return Object.keys(store).length; }
    };
    try { Object.defineProperty(window, "localStorage", { value: mem, configurable: true }); } catch(e2) {}
  }
})();`;

  const mount = hasApp
    ? `\n;(function(){ var rootEl = document.getElementById("root"); if (rootEl && typeof App !== "undefined") { createRoot(rootEl).render(React.createElement(App)); } })();`
    : "";

  return `<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<style>${MINI_UTILS}</style>
<script>${escapeScript(bridge)}</script>
<script>${escapeScript(runtimeJs)}</script>
</head><body><div id="root"></div>
<script>
try {
${escapeScript(userJs)}
${mount}
} catch (err) {
  console.error((err && err.name ? err.name : "Error") + ": " + (err && err.message ? err.message : String(err)));
}
</script></body></html>`;
}

export default function ReactCell({ cell }: { cell: ReactView }) {
  const channel = useId();
  const frameRef = useRef<HTMLIFrameElement>(null);
  const [code, setCode] = useState(cell.code);
  const [version, setVersion] = useState(0);
  const [runId, setRunId] = useState(0);
  const [runtime, setRuntime] = useState<string | null>(null);
  const [doc, setDoc] = useState("");
  const [hasApp, setHasApp] = useState(() => /\b(?:function|const|let|class)\s+App\b/.test(prepareSource(cell.code)));
  const [err, setErr] = useState("");
  const [logs, setLogs] = useState<{ kind: string; text: string }[]>([]);

  useEffect(() => {
    let dead = false;
    loadRuntime()
      .then((rt) => {
        if (dead) return;
        setRuntime(rt);
        const res = compileUserCode(cell.code);
        if (res.ok) {
          setHasApp(res.hasApp);
          setErr("");
          setDoc(buildDoc(rt, res.js, res.hasApp, channel));
        } else {
          setErr(res.error);
        }
      })
      .catch((e) => {
        if (!dead) setErr(e instanceof Error ? e.message : String(e));
      });
    return () => {
      dead = true;
    };
  }, [cell.code, channel]);

  useEffect(() => {
    const onMsg = (ev: MessageEvent) => {
      if (!ev.data || ev.data.ch !== channel) return;
      if (frameRef.current?.contentWindow && ev.source !== frameRef.current.contentWindow) return;
      setLogs((prev) => (prev.length >= 100 ? prev : [...prev, { kind: String(ev.data.kind), text: String(ev.data.text) }]));
    };
    window.addEventListener("message", onMsg);
    return () => window.removeEventListener("message", onMsg);
  }, [channel]);

  const execute = (source: string) => {
    setLogs([]);
    const res = compileUserCode(source);
    if (!res.ok) {
      setErr(res.error);
      return;
    }
    setErr("");
    setHasApp(res.hasApp);
    if (!runtime) return;
    setRunId((n) => n + 1);
    setDoc(buildDoc(runtime, res.js, res.hasApp, channel));
  };

  const run = () => execute(code);
  const reset = () => {
    setCode(cell.code);
    setVersion((v) => v + 1);
    execute(cell.code);
  };

  const title = cell.title || "React·TS 실습";

  return (
    <article className="pc" id={`p-${cell.id}`}>
      <header className="pc-h">
        {cell.page && (
          <button type="button" className="pc-pg" onClick={() => dispatchEvent(new CustomEvent("deck-go", { detail: cell.page }))} aria-label={`${cell.page}쪽 슬라이드 열기`}>
            <Presentation aria-hidden="true" />
            {cell.page}쪽
          </button>
        )}
        <h3>{title}</h3>
      </header>
      {cell.goal && <p>{cell.goal}</p>}
      <div className={hasApp ? "pc-html" : ""}>
        <Editor lang="tsx" value={code} version={version} label={`${title} 코드`} onChange={setCode} onRun={run} />
        {hasApp && doc && <iframe ref={frameRef} key={runId} sandbox="allow-scripts allow-forms" referrerPolicy="no-referrer" title={`${title} 미리보기`} srcDoc={doc} />}
        {!hasApp && doc && <iframe ref={frameRef} key={runId} sandbox="allow-scripts allow-forms" referrerPolicy="no-referrer" title={`${title} 실행`} srcDoc={doc} hidden />}
      </div>
      <div className="pc-bar">
        <button type="button" className="btn pri" onClick={run} disabled={!runtime}>
          <Play aria-hidden="true" />
          실행
        </button>
        <button type="button" className="btn" onClick={reset} disabled={code === cell.code && logs.length === 0 && !err}>
          <RotateCcw aria-hidden="true" />
          처음 코드로
        </button>
      </div>
      {err && <p className="pc-note" role="status">{err}</p>}
      {logs.length > 0 && (
        <pre className="pc-out" tabIndex={0} aria-label="콘솔 출력">
          {logs.map((l, i) => (
            <span key={i} className={l.kind === "err" ? "e" : ""}>
              {l.text}
              {"\n"}
            </span>
          ))}
        </pre>
      )}
    </article>
  );
}
