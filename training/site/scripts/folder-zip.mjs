// 교안 README가 [시작 파일](./start/)처럼 폴더를 가리키면, 그 폴더를 내려받을 zip으로 만들어요.
// 새 라이브러리 없이 Node 표준 기능만 쓰고, 압축하지 않고 시각도 고정해서 내용이 같으면 바이트도 같아요.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { crc32 } from "node:zlib";

// lib/markdown.ts의 folderZip과 같은 규칙이에요. 다른 이름의 폴더 링크는 그대로 둬요.
const COURSE = String.raw`(?:\d+-[a-z0-9-]+|(?:extras|projects)/[a-z0-9-]+)`;
const FOLDER = new RegExp(`^(${COURSE})/(start|starter|src|project|data(?:/[a-z0-9-]+)?)$`);
const SKIP = new Set([".git", ".venv", "node_modules", "__pycache__", ".DS_Store"]);

/** 145-why-rag/data/manual → 145-why-rag/data-manual.zip */
export const zipPath = (rel) => rel.replace(FOLDER, (_, course, folder) => `${course}/${folder.replace("/", "-")}.zip`);

/** README들이 가리키는 폴더를 모아요. start/와 파일이 두 개 이상인 미니 프로젝트의 starter/는 링크가 없어도 넣어요. */
export function linkedFolders(root, dirs) {
  const found = new Set();
  for (const dir of dirs) {
    const readme = path.join(root, dir, "README.md");
    if (fs.existsSync(path.join(root, dir, "start")) && FOLDER.test(`${dir}/start`)) found.add(`${dir}/start`);
    if (fs.existsSync(path.join(root, dir, "starter")) && FOLDER.test(`${dir}/starter`) && filesOf(root, `${dir}/starter`).length > 1) found.add(`${dir}/starter`);
    if (!fs.existsSync(readme)) continue;
    const md = fs.readFileSync(readme, "utf8").split(/^## 강사용[ \t]*$/m, 1)[0].replace(/^(```+|~~~+)[\s\S]*?^\1/gm, "");
    for (const [, href] of md.matchAll(/(?:\]\(|href=")([^)"\s#]+)/g)) {
      if (/^([a-z]+:|\/)/i.test(href)) continue;
      const rel = path.posix.normalize(path.posix.join(dir, decodeURI(href))).replace(/\/$/, "");
      // src/llm.py처럼 파일 하나를 가리키는 링크는 이 규칙에 걸리지 않아요
      if (FOLDER.test(rel)) found.add(rel);
    }
  }
  return [...found].sort();
}

function walk(base, at = "") {
  return fs.readdirSync(path.join(base, at), { withFileTypes: true }).flatMap((entry) => {
    const name = path.posix.join(at, entry.name);
    if (SKIP.has(entry.name)) return [];
    return entry.isDirectory() ? walk(base, name) : [name];
  });
}

/** Git에 올라간 파일만 골라요. 결과는 폴더 기준 경로와 실행 권한이에요. */
function filesOf(root, rel) {
  const base = path.join(root, rel);
  if (!fs.statSync(base, { throwIfNoEntry: false })?.isDirectory()) throw new Error(`${rel}: README가 가리키는 폴더가 없어요`);
  const disk = walk(base);
  const secret = disk.find((name) => /^\.env(\..+)?$/.test(path.posix.basename(name)) && path.posix.basename(name) !== ".env.example");
  if (secret) throw new Error(`${rel}/${secret}: 비밀 값 파일은 내려받는 폴더에 두지 않아요. 이름만 적은 .env.example을 넣어요`);
  let tracked;
  try {
    tracked = execFileSync("git", ["ls-files", "-sz", "--", "."], { cwd: base, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"], maxBuffer: 1 << 26 });
  } catch {
    // Git 기록 없이 소스만 받아 빌드할 때는 폴더에 있는 파일이 곧 올라간 파일이에요
    return disk.map((name) => ({ name, exec: (fs.statSync(path.join(base, name)).mode & 0o100) !== 0 }));
  }
  const files = tracked.split("\0").filter(Boolean).map((line) => {
    const [meta, name] = line.split("\t");
    const mode = meta.split(" ")[0];
    if (mode !== "100644" && mode !== "100755") throw new Error(`${rel}/${name}: 바로 가기나 하위 저장소는 zip에 담지 않아요`);
    return { name, exec: mode === "100755" };
  }).filter(({ name }) => !name.split("/").some((part) => SKIP.has(part)) && fs.existsSync(path.join(base, name)));
  if (!files.length) throw new Error(`${rel}: 폴더가 비었어요. 파일을 넣고 git add 했는지 봐요`);
  return files;
}

/** zip 한 개의 내용. entries는 { name, data, exec }예요. */
export function zip(entries) {
  // 2026-01-01 00:00. 만든 때를 적으면 빌드할 때마다 바이트가 달라져요
  const date = ((2026 - 1980) << 9) | (1 << 5) | 1;
  const body = [], index = [];
  let offset = 0;
  const sorted = entries.map((e) => ({ ...e, name: Buffer.from(e.name.normalize("NFC"), "utf8") })).sort((a, b) => Buffer.compare(a.name, b.name));
  for (const { name, data, exec } of sorted) {
    const common = Buffer.alloc(26);
    common.writeUInt16LE(20, 0); // 푸는 데 필요한 버전 2.0
    common.writeUInt16LE(0x0800, 2); // 이름이 UTF-8이에요. 한글 이름이 깨지지 않아요
    common.writeUInt16LE(0, 4); // 압축하지 않아요
    common.writeUInt16LE(0, 6);
    common.writeUInt16LE(date, 8);
    common.writeUInt32LE(crc32(data), 10);
    common.writeUInt32LE(data.length, 14);
    common.writeUInt32LE(data.length, 18);
    common.writeUInt16LE(name.length, 22);
    body.push(Buffer.from("PK\x03\x04", "latin1"), common, name, data);
    const tail = Buffer.alloc(14);
    tail.writeUInt32LE((((exec ? 0o100755 : 0o100644) << 16) >>> 0), 6);
    tail.writeUInt32LE(offset, 10);
    // 0x0314: Unix에서 만들었다고 적어야 실행 권한이 살아나요
    index.push(Buffer.from("PK\x01\x02\x14\x03", "latin1"), common, tail, name);
    offset += 30 + name.length + data.length;
  }
  const central = Buffer.concat(index);
  const end = Buffer.alloc(22);
  end.write("PK\x05\x06", 0, "latin1");
  end.writeUInt16LE(sorted.length, 8);
  end.writeUInt16LE(sorted.length, 10);
  end.writeUInt32LE(central.length, 12);
  end.writeUInt32LE(offset, 16);
  return Buffer.concat([...body, central, end]);
}

/** 문제 해결 사례(cases/<이름>)의 start와 solution. 압축을 풀면 바로 실행할 수 있게 파일만 담아요. */
export function caseZip(root, rel) {
  return zip(filesOf(root, rel).map(({ name, exec }) => ({ name, exec, data: fs.readFileSync(path.join(root, rel, name)) })));
}

/** start와 starter는 풀면 앱 안의 경로가 바로 나오고, 나머지는 src/처럼 폴더째 나와요. */
export function folderZip(root, rel) {
  const folder = rel.match(FOLDER)[2];
  const prefix = ["start", "starter"].includes(folder) ? "" : `${folder}/`;
  return zip(filesOf(root, rel).map(({ name, exec }) => ({ name: prefix + name, exec, data: fs.readFileSync(path.join(root, rel, name)) })));
}
