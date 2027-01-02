import assert from "node:assert/strict";
import { test } from "node:test";
import { isSiteText, missingFiles, recordProblems } from "./korean-review.mjs";

const readme = "training/87-react-lists/README.md";
const text = "화살표 뒤에 값을 바로 적으면\n`return` 없이도 그 값을 반환해요. 둘째 문장이에요. 셋째 문장이에요.";
const read = (file) => (file === readme ? text : null);
const good = {
  files: ["training/87-react-lists"], writer: "React 강의 세션", reader: "한국어 검토 세션", read: 143, fixed: 92,
  samples: [
    { file: readme, before: "화살표 함수 뒤에 값을 바로 두면 그 값을 돌려줘요.", after: "화살표 뒤에 값을 바로 적으면 `return` 없이도 그 값을 반환해요." },
    { file: readme, before: "둘째는 이래요.", after: "둘째 문장이에요." },
    { file: readme, before: "셋째는 이래요.", after: "셋째 문장이에요." },
  ],
};

test("고친 문장이 글에 있으면 통과해요", () => assert.deepEqual(recordProblems("a", good, read), []));
test("쓴 세션과 읽은 세션이 같으면 막아요", () =>
  assert.match(recordProblems("a", { ...good, reader: good.writer }, read).join(), /쓰지 않은 세션/));
test("고친 문장이 글에 없으면 막아요", () =>
  assert.match(recordProblems("a", { ...good, samples: [{ ...good.samples[0], after: "없는 문장" }, ...good.samples.slice(1)] }, read).join(), /고친 문장이/));
test("고친 문장을 안 적으면 막아요", () =>
  assert.match(recordProblems("a", { ...good, samples: [] }, read).join(), /3개/));
test("기록이 없는 글만 알려요", () => {
  const added = { [readme]: 900, "training/88-react-state-effect/quiz.json": 900, "training/89-x/README.md": 20, "training/tools/a.py": 900 };
  const missing = missingFiles(added, [good]);
  assert.equal(missing.length, 1);
  assert.match(missing[0], /^training\/88-/);
});
test("만들어진 슬라이드는 세지 않아요", () => {
  assert.equal(isSiteText("training/87-react-lists/slides/cond.html"), false);
  assert.equal(isSiteText("training/87-react-lists/tools/slides.py"), true);
  assert.equal(isSiteText("training/site/content/ax/evaluation.md"), true);
});
