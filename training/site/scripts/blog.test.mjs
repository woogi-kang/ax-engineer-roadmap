import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { checkPost, readPosts, splitBlocks, splitPost } from "../lib/blog-files.mjs";

const FACTS = { 뉴스: ["원문 | [공지](https://example.com)", "확인한 날 | 2026년 12월 28일"], 팁: ["쓴 도구 | uv 0.14.0", "확인한 날 | 2026년 12월 28일"], 후기: ["기간 | 이틀", "범위 | 실습 실행"] };
const post = (over = {}, body = "본문이에요.", facts = FACTS[over.category ?? "팁"] ?? []) => {
  const meta = { title: "제목", date: "2026-12-28", category: "팁", summary: "한 줄 설명", author: "octocat", ...over };
  return `---\n${Object.entries(meta).filter(([, v]) => v !== null).map(([k, v]) => `${k}: ${v}`).join("\n")}\n${facts.map((f) => `fact: ${f}\n`).join("")}---\n\n${body}\n`;
};
const has = (errors, text) => assert.ok(errors.some((e) => e.includes(text)), `"${text}"가 없어요: ${errors.join(" / ")}`);

test("양식을 지킨 글은 문제가 없어요", () => {
  assert.deepEqual(checkPost("good-post", post()), []);
  assert.deepEqual(checkPost("good-post", post().replaceAll("\n", "\r\n")), []);
});

test("값의 콜론과 따옴표를 그대로 읽어요", () => {
  const { meta, body } = splitPost(post({ title: '"uv 0.12: 달라진 점"' }));
  assert.equal(meta.title, "uv 0.12: 달라진 점");
  assert.equal(body.trim(), "본문이에요.");
});

test("빠지거나 틀린 글 정보를 알려 줘요", () => {
  has(checkPost("a", "본문만 있어요"), "글 정보가 없어요");
  has(checkPost("a", post({ summary: null })), "summary가 비었어요");
  has(checkPost("a", post({ category: "공지" })), "category는");
  has(checkPost("a", post({ date: "2026-02-30" })), "date는");
  has(checkPost("a", post({ updated: "2026-12-27" })), "앞서요");
  has(checkPost("a", post({ tags: "ai" })), "모르는 글 정보 tags");
  has(checkPost("a", post({ author: "홍길동" })), "GitHub 아이디만");
  has(checkPost("a", post({ summary: "가".repeat(121) })), "120자까지");
  has(checkPost("Bad_Name", post()), "폴더 이름은");
});

test("분류마다 꼭 적는 fact가 있어야 해요", () => {
  for (const category of Object.keys(FACTS)) {
    assert.deepEqual(checkPost("a", post({ category })), []);
    for (const f of FACTS[category]) has(checkPost("a", post({ category }, "본문", FACTS[category].filter((x) => x !== f))), f.split(" | ")[0]);
  }
  has(checkPost("a", post({ category: "뉴스" }, "본문", ["원문 | 공식 블로그", "확인한 날 | 오늘"])), "[제목](https://주소)");
  has(checkPost("a", post({}, "본문", [...FACTS.팁, "이름만"])), "이름 | 값");
  has(checkPost("a", post({}, "본문", [...FACTS.팁, "가 | 1", "나 | 2", "다 | 3"])), "4줄까지");
  assert.deepEqual(checkPost("a", post({ category: "뉴스" }, "본문", ["원문 | 이 글"])), []);
});

test("고친 날과 고친 내용은 함께 적어요", () => {
  has(checkPost("a", post({ updated: "2026-12-29" })), "함께 적어요");
  has(checkPost("a", post({ change: "명령을 고쳤어요" })), "함께 적어요");
  assert.deepEqual(checkPost("a", post({ updated: "2026-12-29", change: "명령을 고쳤어요" })), []);
});

test("숨은 표시 아래의 목록, 표, 링크를 칸으로 나눠요", () => {
  const { blocks, errors } = splitBlocks("앞\n\n<!-- steps -->\n1. 고치기\n2. **확인**\n\n<!-- rows -->\n| 가 | 나 | 다 |\n| --- | --- | --- |\n| 1 | 2 | 3 |\n\n<!-- button -->\n[열기](https://example.com)\n\n뒤\n\n```\n<!-- steps -->\n```");
  assert.deepEqual(errors, []);
  assert.deepEqual(blocks.map((b) => b.kind), ["md", "steps", "rows", "button", "md"]);
  assert.deepEqual(blocks[1].steps, [{ text: "고치기", human: false }, { text: "확인", human: true }]);
  assert.deepEqual(blocks[2].rows, [{ title: "1", sub: "2", note: "3" }]);
  assert.deepEqual([blocks[3].label, blocks[3].href], ["열기", "https://example.com"]);
  has(checkPost("a", post({}, "<!-- steps -->\n그냥 글")), "바로 아래 줄");
  assert.deepEqual(checkPost("a", post({}, "<!-- 나중에 고칠 것 -->\n그냥 글")), []);
  has(checkPost("a", post({}, "<!-- cards -->\n1. 가")), "모르는 표시");
});

test("본문의 태그는 막고 코드 칸 속 예시는 놔둬요", () => {
  has(checkPost("a", post({}, "<script>alert(1)</script>")), "스크립트");
  has(checkPost("a", post({}, '<img src="./img/a.png" onerror="x()">')), "스크립트");
  has(checkPost("a", post({}, "[여기](javascript:x)")), "javascript:");
  has(checkPost("a", post({}, "# 큰 제목")), "# 제목");
  has(checkPost("a", post({}, "![](./img/a.png)")), "그림에는");
  assert.deepEqual(checkPost("a", post({}, "```html\n<script>1</script>\n# 주석\n```\n\n`<iframe>`은 이렇게 적어요.")), []);
});

test("새 글이 위에 오고, 틀린 글이나 빈 폴더가 있으면 멈춰요", () => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "blog-"));
  const write = (slug, text) => {
    fs.mkdirSync(path.join(root, "blog", slug), { recursive: true });
    if (text) fs.writeFileSync(path.join(root, "blog", slug, "README.md"), text);
  };
  try {
    fs.mkdirSync(path.join(root, "blog"));
    assert.throws(() => readPosts(root), /글이 하나도 없어요/);
    write("old", post({ date: "2026-12-01" }));
    write("b-same", post());
    write("a-same", post());
    assert.deepEqual(readPosts(root).map((p) => p.slug), ["a-same", "b-same", "old"]);
    write("cover", post({ cover: "./img/none.png" }));
    assert.throws(() => readPosts(root), /cover 그림이 없어요/);
    fs.rmSync(path.join(root, "blog", "cover"), { recursive: true });
    write("broken", post({ title: null }));
    write("empty");
    assert.throws(() => readPosts(root), (err) => /broken.*title/.test(err.message) && /empty: README\.md가 없어요/.test(err.message));
  } finally {
    fs.rmSync(root, { recursive: true, force: true });
  }
});
