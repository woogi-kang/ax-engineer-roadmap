import assert from "node:assert/strict";
import { test } from "node:test";
import { onRequest } from "../functions/_middleware.js";
import { clipText, fitTitle, joinDescription, lessonName, titleWidth, TITLE_WIDTH } from "../lib/seo-text.ts";

const visit = (url) => onRequest({ request: new Request(url), next: async () => new Response("page") });

test("www와 옮긴 주소는 대표 주소로 한 번에 보내요", async () => {
  for (const [from, to] of [
    ["https://www.axroadmap.com/", "https://axroadmap.com/"],
    ["https://www.axroadmap.com/ax/?a=1", "https://axroadmap.com/ax/?a=1"],
    ["https://www.axroadmap.com/extras/pr-review/", "https://axroadmap.com/chapters/122-pr-review/"],
    ["https://axroadmap.com/extras/pr-review/?a=1", "https://axroadmap.com/chapters/122-pr-review/?a=1"],
    ["https://axroadmap.com/tips/harness/", "https://axroadmap.com/tips/#harness"],
    ["https://axroadmap.com/tips/harness?a=1", "https://axroadmap.com/tips/?a=1#harness"],
    ["https://dev.axroadmap.com/tips/harness/", "https://dev.axroadmap.com/tips/#harness"],
  ]) {
    const res = await visit(from);
    assert.equal(res.status, 301, from);
    assert.equal(res.headers.get("Location"), to);
  }
});

test("운영 주소는 색인을 막지 않고 시험 사이트는 모두 막아요", async () => {
  const live = await visit("https://axroadmap.com/tips/harness/start/");
  assert.equal(live.status, 200);
  assert.equal(live.headers.get("X-Robots-Tag"), null);
  for (const host of ["dev.axroadmap.com", "abc.pages.dev"]) {
    assert.equal((await visit(`https://${host}/`)).headers.get("X-Robots-Tag"), "noindex, nofollow");
  }
});

test("과목이 빠진 강의 제목에만 과목 이름을 붙여요", () => {
  const name = (dir, title, stageTitle, track = "AI") => lessonName({ dir, title, stageTitle, track });
  assert.equal(name("68-js-loops", "반복문", "자바스크립트", "웹"), "자바스크립트 반복문");
  assert.equal(name("62-css-flex", "flex로 가로 배치하기", "HTML과 CSS", "웹"), "CSS flex로 가로 배치하기");
  assert.equal(name("207-fastapi-redis", "Redis 캐시", "FastAPI", "파이썬"), "FastAPI Redis 캐시");
  assert.equal(name("146-embeddings", "임베딩과 유사도", "RAG"), "RAG 임베딩과 유사도");
  assert.equal(name("145-why-rag", "왜 RAG인가", "RAG"), "왜 RAG인가");
  assert.equal(name("162-langgraph-state", "LangGraph 1: 상태와 분기", "LangChain과 LangGraph"), "LangGraph 1: 상태와 분기");
  assert.equal(name("15-python-dict", "딕셔너리", "파이썬 프로그래밍", "파이썬"), "파이썬 딕셔너리");
});

test("설명은 문장 단위로 잇고 길면 문장이나 쉼표에서 잘라요", () => {
  assert.equal(joinDescription(["조건을 골라요", "무료 강의예요."]), "조건을 골라요. 무료 강의예요.");
  assert.equal(joinDescription(["가".repeat(150), "뒤 문장이에요."], 155), `${"가".repeat(150)}.`);
  assert.equal(clipText("첫 문장이에요. 둘째 문장은 길어서 넘쳐요.", 16), "첫 문장이에요.");
  assert.ok(clipText("가나다 ".repeat(100), 160).length <= 160);
});

test("폭을 넘는 제목은 짧은 후보를 골라요", () => {
  const long = "파이썬 데이터 시각화와 연습 데이터 만들기 · 기초 무료 강의";
  assert.ok(titleWidth(`${long} · AX Engineer Roadmap`) > TITLE_WIDTH);
  assert.equal(fitTitle([`${long} · AX Engineer Roadmap`, long]), long);
});
