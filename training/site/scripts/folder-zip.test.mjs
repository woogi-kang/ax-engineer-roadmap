// 폴더 zip을 임시 Git 저장소에서 만들어, 파이썬 zipfile로 풀어 봐요.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { after, test } from "node:test";
import { folderZip, linkedFolders, zipPath } from "./folder-zip.mjs";

const made = [];
after(() => { for (const dir of made) fs.rmSync(dir, { recursive: true, force: true }); });

function repo(files, { add = true } = {}) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "folder-zip-"));
  made.push(root);
  for (const [name, text] of Object.entries(files)) {
    fs.mkdirSync(path.dirname(path.join(root, name)), { recursive: true });
    fs.writeFileSync(path.join(root, name), text);
  }
  const git = (...args) => execFileSync("git", args, { cwd: root, stdio: "ignore" });
  git("init", "-q");
  if (add) git("add", "-f", ".");
  return { root, git };
}

/** 이름 → [내용, 권한]. 우리가 만든 zip을 다른 구현으로 읽어요. */
function unpack(buffer) {
  const script = "import io,json,sys,zipfile\nz=zipfile.ZipFile(io.BytesIO(sys.stdin.buffer.read()))\nassert z.testzip() is None\nprint(json.dumps({i.filename:[z.read(i).decode(),oct(i.external_attr>>16)] for i in z.infolist()}))";
  return JSON.parse(execFileSync("python3", ["-c", script], { input: buffer, encoding: "utf8", env: { ...process.env, PYTHONIOENCODING: "utf8" } }));
}

const LESSON = "90-react-filter";

test("start는 폴더 이름 없이, 점 파일과 한글 이름과 실행 권한까지 담아요", () => {
  const { root, git } = repo({
    [`${LESSON}/start/src/App.tsx`]: "앱",
    [`${LESSON}/start/public/메뉴판.txt`]: "라떼",
    [`${LESSON}/start/.gitignore`]: "node_modules/\n.env*\n!.env.example\n",
    [`${LESSON}/start/.env.example`]: "DATABASE_URL=\n",
    [`${LESSON}/start/.github/pull_request_template.md`]: "무엇을 바꿨나요",
    [`${LESSON}/start/run.sh`]: "echo hi\n",
    [`${LESSON}/start/node_modules/a/index.js`]: "빼요",
  });
  fs.chmodSync(path.join(root, LESSON, "start/run.sh"), 0o755);
  git("update-index", "--chmod=+x", `${LESSON}/start/run.sh`);
  const got = unpack(folderZip(root, `${LESSON}/start`));
  assert.deepEqual(Object.keys(got).sort(), [".env.example", ".github/pull_request_template.md", ".gitignore", "public/메뉴판.txt", "run.sh", "src/App.tsx"]);
  assert.equal(got["public/메뉴판.txt"][0], "라떼");
  assert.equal(got["run.sh"][1], "0o100755");
  assert.equal(got["src/App.tsx"][1], "0o100644");
});

test("src, data, data/manual, project는 폴더째 담아요", () => {
  const { root } = repo({ "145-why-rag/src/a.py": "1", "145-why-rag/data/manual/hours.md": "2", "145-why-rag/project/.claude/settings.json": "{}" });
  const names = (rel) => Object.keys(unpack(folderZip(root, `145-why-rag/${rel}`)));
  assert.deepEqual(names("src"), ["src/a.py"]);
  assert.deepEqual(names("data"), ["data/manual/hours.md"]);
  assert.deepEqual(names("data/manual"), ["data/manual/hours.md"]);
  assert.deepEqual(names("project"), ["project/.claude/settings.json"]);
  assert.equal(zipPath("145-why-rag/data/manual"), "145-why-rag/data-manual.zip");
  assert.equal(zipPath("extras/fonts/start"), "extras/fonts/start.zip");
});

test("미니 프로젝트의 starter는 폴더 이름 없이, 하위 폴더와 .env.example까지 담아요", () => {
  const at = "projects/cafe-manual-bot";
  const { root } = repo({
    [`${at}/starter/data/manual/refund.md`]: "환불",
    [`${at}/starter/src/rag.py`]: "1",
    [`${at}/starter/.env.example`]: "OPENAI_API_KEY=\n",
    [`${at}/starter/node_modules/a/index.js`]: "빼요",
    [`${at}/starter/src/__pycache__/rag.pyc`]: "빼요",
    [`${at}/solution/src/rag.py`]: "답안",
  });
  assert.deepEqual(Object.keys(unpack(folderZip(root, `${at}/starter`))).sort(), [".env.example", "data/manual/refund.md", "src/rag.py"]);
  assert.equal(zipPath(`${at}/starter`), `${at}/starter.zip`);
  fs.writeFileSync(path.join(root, at, "starter/.env"), "OPENAI_API_KEY=1");
  assert.throws(() => linkedFolders(root, [at]), /비밀 값 파일/);
  assert.throws(() => folderZip(root, `${at}/starter`), /비밀 값 파일/);
});

test("starter는 파일이 두 개 이상이거나 README가 가리킬 때만 zip으로 만들어요", () => {
  const { root } = repo({
    "projects/two/README.md": "[books.py](./starter/books.py)",
    "projects/two/starter/books.py": "1",
    "projects/two/starter/.gitignore": "2",
    "projects/one/README.md": "[books.json](./starter/books.json)",
    "projects/one/starter/books.json": "[]",
    "projects/one/solution/a.txt": "a",
    "projects/one/solution/b.txt": "b",
    "projects/linked/README.md": "[시작 파일](./starter/)",
    "projects/linked/starter/books.json": "[]",
    "projects/none/README.md": "빈 폴더에서 시작해요.",
  });
  assert.deepEqual(linkedFolders(root, ["one", "two", "linked", "none"].map((name) => `projects/${name}`)), ["projects/linked/starter", "projects/two/starter"]);
});

test("내용이 같으면 만든 곳과 때가 달라도 바이트가 같아요", () => {
  const files = { [`${LESSON}/start/b.txt`]: "b", [`${LESSON}/start/a.txt`]: "a" };
  const one = repo(files), two = repo(Object.fromEntries(Object.entries(files).reverse()));
  fs.utimesSync(path.join(two.root, LESSON, "start/a.txt"), 1, 1);
  assert.ok(folderZip(one.root, `${LESSON}/start`).equals(folderZip(two.root, `${LESSON}/start`)));
});

test("없는 폴더, 빈 폴더, 비밀 값 파일, 바로 가기가 있으면 멈춰요", () => {
  const { root } = repo({ [`${LESSON}/README.md`]: "" });
  assert.throws(() => folderZip(root, `${LESSON}/start`), /폴더가 없어요/);
  fs.mkdirSync(path.join(root, LESSON, "start"));
  assert.throws(() => folderZip(root, `${LESSON}/start`), /비었어요/);
  for (const folder of ["start", "starter", "src", "data", "project"]) for (const name of [".env", ".env.local", "app/.env.production"]) {
    const bad = repo({ [`${LESSON}/${folder}/a.txt`]: "a", [`${LESSON}/${folder}/${name}`]: "KEY=1" });
    assert.throws(() => folderZip(bad.root, `${LESSON}/${folder}`), /비밀 값 파일/, `${folder}/${name}`);
  }
  const link = repo({ [`${LESSON}/start/a.txt`]: "a" });
  fs.symlinkSync("a.txt", path.join(link.root, LESSON, "start/b.txt"));
  link.git("add", ".");
  assert.throws(() => folderZip(link.root, `${LESSON}/start`), /바로 가기/);
});

test("Git에 올리지 않은 파일은 담지 않아요", () => {
  const { root } = repo({ [`${LESSON}/start/a.txt`]: "a" });
  fs.writeFileSync(path.join(root, LESSON, "start/memo.txt"), "내 메모");
  assert.deepEqual(Object.keys(unpack(folderZip(root, `${LESSON}/start`))), ["a.txt"]);
  const none = repo({ [`${LESSON}/start/a.txt`]: "a" }, { add: false });
  assert.throws(() => folderZip(none.root, `${LESSON}/start`), /git add/);
});

test("README에서 정해 둔 이름의 폴더 링크만 모아요", () => {
  const { root } = repo({
    [`${LESSON}/README.md`]: [
      "[시작 파일](./start/) [앞 강의](../89-props/start) [코드](./src) [매뉴얼](./data/manual) <a href=\"./project/\">프로젝트</a>",
      "[파일](./src/a.py) [예제](./example) [단계](./tools/stages) [바깥](https://example.com/start/)",
      "```md\n[보기](../91-x/start/)\n```",
      "## 강사용\n[원본](../92-x/src)",
    ].join("\n"),
    "extras/fonts/README.md": "[시작 파일](./start/)",
  });
  assert.deepEqual(linkedFolders(root, [LESSON, "extras/fonts"]), [
    "89-props/start", `${LESSON}/data/manual`, `${LESSON}/project`, `${LESSON}/src`, `${LESSON}/start`, "extras/fonts/start",
  ]);
});
