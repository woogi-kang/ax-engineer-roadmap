"use client";

import { useEffect, useState } from "react";
import Editor from "./Editor";

export type HtmlView = { id: string; page?: number; title?: string; goal?: string; code: string };

const head = `<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<style>body{overflow-wrap:anywhere}a{color:blue;text-decoration:underline}</style></head>`;

// template 안에서는 리소스를 받지 않아요. 주소 이동이 가능한 태그와 속성을 뺀 뒤
// 스크립트와 동일 출처 권한이 없는 프레임에만 넘겨요.
// meta는 통째로 빼요. 강의에서 다루는 charset과 viewport는 남겨도 화면이 같아요. srcdoc은 언제나 UTF-8이고, viewport는 iframe 안에서 듣지 않아요.
// 다른 주소로 보내는 refresh는 sandbox가 막지만 여기서도 빼요. color-scheme은 남기면 바탕색이 바뀌지만 다루는 강의가 없어요.
// 보내기를 눌렀을 때 입력 검사 말풍선이 뜨도록 allow-forms만 열어요. 검사를 통과한 폼은 CSP의 form-action 'none'이 막고,
// 주소도 어디에도 없는 form.invalid로 바꿔서 적은 값이 밖으로 나가지 않아요.
function preview(code: string) {
  const t = document.createElement("template");
  t.innerHTML = code;
  t.content.querySelectorAll("script,iframe,frame,object,embed,base,meta,link").forEach(el => el.remove());
  t.content.querySelectorAll("*").forEach(el => {
    for (const attr of [...el.attributes]) {
      const name = attr.localName.toLowerCase();
      if (name === "href" && attr.value.startsWith("#")) {
        // 56강의 페이지 내 이동은 바깥 교안 URL 대신 이 미리보기 안에서 처리해요.
        attr.value = "about:srcdoc" + attr.value;
      } else if (name.startsWith("on") || ["target", "ping", "action", "formaction", "download", "href"].includes(name)) {
        el.removeAttributeNode(attr);
      }
    }
  });
  t.content.querySelectorAll("form").forEach(form => form.setAttribute("action", "https://form.invalid/"));
  return head + t.innerHTML + "</html>";
}

export default function HtmlCell({ cell }: { cell: HtmlView }) {
  const [code, setCode] = useState(cell.code);
  const [version, setVersion] = useState(0);
  const [doc, setDoc] = useState("");
  useEffect(() => {
    const timer = window.setTimeout(() => setDoc(preview(code)), code === cell.code ? 0 : 150);
    return () => window.clearTimeout(timer);
  }, [code, cell.code]);
  function reset() {
    setCode(cell.code);
    setVersion(v => v + 1);
  }
  const title = cell.title || "HTML 실습";
  return (
    <article className="pc" id={`p-${cell.id}`}>
      <header className="pc-h">
        {cell.page && (
          <button type="button" className="pc-pg" onClick={() => dispatchEvent(new CustomEvent("deck-go", { detail: cell.page }))} aria-label={`${cell.page}쪽 슬라이드 열기`}>
            {cell.page}쪽
          </button>
        )}
        <h3>{title}</h3>
        <button className="btn" type="button" onClick={reset} disabled={code === cell.code}>처음 코드로</button>
      </header>
      {cell.goal && <p>{cell.goal}</p>}
      <div className="pc-html">
        <Editor lang="html" value={code} version={version} label={title + " 코드"}
          onChange={setCode} onRun={() => setDoc(preview(code))} />
        <iframe sandbox="allow-forms" referrerPolicy="no-referrer" title={title + " 미리보기"} srcDoc={doc} />
      </div>
    </article>
  );
}
