import assert from "node:assert/strict";
import { test } from "node:test";
import { aliasOf } from "../lib/search-alias.ts";

const has = (text, name) => aliasOf(text).split(" ").includes(name);

test("영문 제목을 한글 이름으로 찾아요", () => {
  for (const [title, name] of [["Git 시작하기", "깃"], ["GitHub로 협업하기", "깃허브"], ["Docker 이미지", "도커"], ["React 상태", "리액트"], ["Next.js 라우팅", "넥스트"], ["LangChain 첫 호출", "랭체인"], ["pandas로 표 다루기", "판다스"], ["SQL 조회", "에스큐엘"]])
    assert.ok(has(title, name), `${title} → ${name}`);
});
test("한글 제목을 영문 이름과 흔한 다른 표기로 찾아요", () => {
  assert.ok(has("파이썬 기초", "Python"));
  assert.ok(has("파이썬으로 표 읽기", "파이선"));
  assert.ok(has("자바스크립트 함수", "JavaScript"));
});
test("낱말 가운데에 든 글자는 도구로 보지 않아요", () => {
  assert.equal(aliasOf("digit를 드래그해요"), "");
  assert.equal(aliasOf("HTTPS 인증서"), "");
  assert.ok(!has("LangGraph의 노드와 엣지", "Node.js"));
});
test("이미 있는 이름은 되풀이하지 않아요", () => {
  assert.ok(!has("도커(Docker) 시작하기", "도커"));
});
