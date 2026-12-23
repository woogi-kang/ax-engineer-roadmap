"use client";

import { useEffect, useId, useRef, useState } from "react";
import { Play, RotateCcw, Presentation } from "lucide-react";
import Editor from "./Editor";

export type DomView = { id: string; page?: number; title?: string; goal?: string; code: string };

// allow-forms가 없으면 submit 이벤트와 입력 검사 말풍선까지 막혀요. 바깥 주소로 보내는 폼은 아래 CSP의 form-action 'none'이 막아요.
function buildDoc(code: string, channel: string) {
  const safeChannel = JSON.stringify(channel);
  const bridge = `<script>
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
})();
</script>`;
  const head = `<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<style>body{font-family:system-ui,-apple-system,sans-serif;margin:12px;overflow-wrap:anywhere;line-height:1.5}button,input,select{font:inherit}</style>${bridge}</head><body>`;
  return `${head}${code}</body></html>`;
}

export default function DomCell({ cell }: { cell: DomView }) {
  const channel = useId();
  const frameRef = useRef<HTMLIFrameElement>(null);
  const [code, setCode] = useState(cell.code);
  const [version, setVersion] = useState(0);
  const [runId, setRunId] = useState(0);
  const [doc, setDoc] = useState("");
  const [logs, setLogs] = useState<{ kind: string; text: string }[]>([]);

  useEffect(() => {
    const onMsg = (ev: MessageEvent) => {
      if (!ev.data || ev.data.ch !== channel) return;
      if (frameRef.current?.contentWindow && ev.source !== frameRef.current.contentWindow) return;
      setLogs((prev) => (prev.length >= 100 ? prev : [...prev, { kind: String(ev.data.kind), text: String(ev.data.text) }]));
    };
    window.addEventListener("message", onMsg);
    setDoc(buildDoc(cell.code, channel));
    return () => window.removeEventListener("message", onMsg);
  }, [cell.code, channel]);

  const run = () => {
    setLogs([]);
    setRunId((n) => n + 1);
    setDoc(buildDoc(code, channel));
  };

  const reset = () => {
    setCode(cell.code);
    setVersion((v) => v + 1);
    setLogs([]);
    setRunId((n) => n + 1);
    setDoc(buildDoc(cell.code, channel));
  };

  const title = cell.title || "DOM·이벤트 실습";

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
      <div className="pc-html">
        <Editor lang="html" value={code} version={version} label={`${title} 코드`} onChange={setCode} onRun={run} />
        {doc && <iframe ref={frameRef} key={runId} sandbox="allow-scripts allow-forms" referrerPolicy="no-referrer" title={`${title} 미리보기`} srcDoc={doc} />}
      </div>
      <div className="pc-bar">
        <button type="button" className="btn pri" onClick={run}>
          <Play aria-hidden="true" />
          다시 실행
        </button>
        <button type="button" className="btn" onClick={reset} disabled={code === cell.code && logs.length === 0}>
          <RotateCcw aria-hidden="true" />
          처음 코드로
        </button>
      </div>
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
