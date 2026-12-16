// 자바스크립트 실습 칸 워커. 브라우저 내장 JS 엔진을 쓰므로 추가 다운로드가 없어요.
import { makeJs } from "./js-core.mjs";

const engine = makeJs();

async function handle({ id, cell, warm }) {
  try {
    if (warm) return postMessage({ type: "ready" });
    postMessage({ type: "status", text: "running", id });
    let pending = "";
    let timer = null;
    const flush = () => {
      if (pending) postMessage({ type: "chunk", id, text: pending });
      pending = "";
      timer = null;
    };
    const r = await engine.run(cell, (s) => {
      pending += s;
      if (!timer) timer = setTimeout(flush, 30);
    });
    if (timer) clearTimeout(timer);
    flush();
    postMessage({ type: "done", id, out: r.out, status: r.status, ms: r.ms });
  } catch (err) {
    postMessage({ type: "fail", id, text: String(err && err.message ? err.message : err) });
  }
}

let queue = Promise.resolve();
onmessage = ({ data }) => { queue = queue.then(() => handle(data)); };
