"use client";

import { useState } from "react";

export type HtmlView = { id: string; page?: number; title?: string; goal?: string; code: string };

const head = `<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'"><style>body{overflow-wrap:anywhere}</style>`;

export default function HtmlCell({ cell }: { cell: HtmlView }) {
  const [code, setCode] = useState(cell.code);
  const title = cell.title || "HTML 실습";
  return (
    <article className="pc">
      <header className="pc-h">
        {cell.page && (
          <button type="button" className="pc-pg" onClick={() => dispatchEvent(new CustomEvent("deck-go", { detail: cell.page }))} aria-label={`${cell.page}쪽 슬라이드 열기`}>
            {cell.page}쪽
          </button>
        )}
        <h3>{title}</h3>
        <button className="btn" type="button" onClick={() => setCode(cell.code)}>처음 코드로</button>
      </header>
      {cell.goal && <p>{cell.goal}</p>}
      <textarea aria-label={title + " 코드"} value={code} spellCheck={false}
        onChange={e => setCode(e.target.value)} rows={8}
        style={{ width: "100%", resize: "vertical", fontFamily: "monospace", padding: 12, background: "var(--card)", color: "inherit" }} />
      <iframe sandbox="" referrerPolicy="no-referrer" title={title + " 미리보기"} srcDoc={head + code}
        style={{ width: "100%", height: 220, background: "white", border: "1px solid var(--line)" }} />
    </article>
  );
}
