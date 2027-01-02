// 레포의 README를 사이트 본문 HTML로 바꿔요.
// curriculum.json이 만든 맨 위 표와 맨 아래 이동 링크는 사이트가 따로 그려서 빼고,
// 레포 안 링크는 사이트 주소나 GitHub 주소로 바꿔요.
import fs from "node:fs";
import path from "node:path";
import { unified } from "unified";
import remarkParse from "remark-parse";
import remarkGfm from "remark-gfm";
import remarkRehype from "remark-rehype";
import rehypeRaw from "rehype-raw";
import rehypeSlug from "rehype-slug";
import rehypeStringify from "rehype-stringify";
import { visit } from "unist-util-visit";
import type { Root, Element } from "hast";
import { ROOT, REPO_URL } from "./content";
import { rehypeHighlight } from "./highlight";
import { publicImageSize } from "./image-size";

const courseDir = /^(?:\d+-[a-z0-9-]+|extras\/[a-z0-9-]+)$/;
const decks = path.join(ROOT, "site/public/decks");

// 폴더째 받는 zip이에요. 만드는 쪽(scripts/folder-zip.mjs)과 규칙이 같아야 해요.
const folderLink = /^((?:\d+-[a-z0-9-]+|(?:extras|projects)\/[a-z0-9-]+))\/(start|starter|src|project|data(?:\/[a-z0-9-]+)?)$/;

/** 빌드 전에 복사한 수업 자료만 노출해요. 제작용 slides와 tools 폴더는 탐색하지 않아요. */
export function lessonFiles(dir: string) {
  const base = path.join(decks, dir);
  if (!courseDir.test(dir) || !fs.existsSync(base)) return [];
  return fs.readdirSync(base, { recursive: true, encoding: "utf8" })
    .map((name) => name.split(path.sep).join("/"))
    .filter((name) => (/\.(?:html|sql|csv|js|css|png|jpg|json|ipynb|py|zip)$/i.test(name) || /^data\/.+\.md$/i.test(name)) && !/-slides\.html$/i.test(name))
    // 한 번에 받는 zip을 맨 앞에 둬요
    .sort((a, b) => Number(b.endsWith(".zip")) - Number(a.endsWith(".zip")) || a.localeCompare(b, "en", { numeric: true }));
}

/** 레포 안 경로(README가 있는 폴더 기준)를 사이트 주소로 바꿔요. */
export function mapRepoLink(fromDir: string, href: string): string {
  // "/"로 시작하면 이미 사이트 주소예요(예: 미니 프로젝트 그림 /projects/...)
  if (/^([a-z]+:|#|\/)/i.test(href)) return href;
  const [p, hash = ""] = href.split("#");
  const h = hash ? `#${hash}` : "";
  if (!p) return h;
  const rel = path.posix.normalize(path.posix.join(fromDir, decodeURI(p))).replace(/\/$/, "");
  let m: RegExpMatchArray | null;
  if (rel === "README.md" || rel === "." || rel === "") return `/${h}`;
  if ((m = rel.match(/^(\d{2,}-[a-z0-9-]+)(\/README\.md)?$/))) return `/chapters/${m[1]}/${h}`;
  if ((m = rel.match(/^extras\/([a-z0-9-]+)(\/README\.md)?$/))) return `/extras/${m[1]}/${h}`;
  if (/^extras(\/README\.md)?$/.test(rel)) return `/tips/${h}`;
  if ((m = rel.match(/^projects\/([a-z0-9-]+)(\/README\.md)?$/))) return `/lectures/projects/${m[1]}/${h}`;
  if (/^projects(\/README\.md)?$/.test(rel)) return `/lectures/projects/${h}`;
  // 문제 해결 사례의 앱 폴더는 zip으로, 그림은 복사한 파일로 이어요(scripts/copy-assets.mjs)
  if ((m = rel.match(/^cases\/([a-z0-9-]+)(\/README\.md)?$/))) return `/lectures/cases/${m[1]}/${h}`;
  if (/^cases(\/README\.md)?$/.test(rel)) return `/lectures/cases/${h}`;
  if ((m = rel.match(/^cases\/([a-z0-9-]+)\/(?:(start|solution)|(img\/.+))$/))) {
    const url = `/decks/cases/${m[1]}/${m[2] ? `${m[2]}.zip` : m[3]}`;
    if (!fs.existsSync(path.join(ROOT, "site/public", url))) throw new Error(`${fromDir}/README.md: ${href} 파일이 없어요. node scripts/copy-assets.mjs를 다시 돌려요`);
    return url;
  }
  // 미니 프로젝트의 시작 파일과 예시 답안은 빌드 전에 public/projects로 복사해요(scripts/copy-assets.mjs)
  if (/^projects\/[a-z0-9-]+\/(starter|solution)(\/.+)?$/.test(rel)) {
    const stat = fs.statSync(path.join(ROOT, rel), { throwIfNoEntry: false });
    if (stat?.isFile()) return `/${encodeURI(rel)}${h}`;
  }
  if ((m = rel.match(/^updates\/([^/]+)(\/README\.md)?$/))) return `/updates/${m[1]}/${h}`;
  if (/^updates(\/README\.md)?$/.test(rel)) return `/updates/${h}`;
  if ((m = rel.match(/^updates\/([^/]+)\/img\/(.+)$/))) return `/updates/${m[1]}/img/${m[2]}`;
  if ((m = rel.match(/^blog\/([^/]+)(\/README\.md)?$/)) && m[1] !== "README.md") return `/blog/${m[1]}/${h}`;
  if (/^blog(\/README\.md)?$/.test(rel)) return `/blog/${h}`;
  if ((m = rel.match(/^blog\/([^/]+)\/img\/(.+)$/))) return `/blog/${m[1]}/img/${m[2]}`;
  if ((m = rel.match(folderLink))) {
    const zip = `${m[1]}/${m[2].replace("/", "-")}.zip`;
    const url = zip.startsWith("projects/") ? `/${zip}` : `/decks/${zip}`;
    if (!fs.existsSync(path.join(ROOT, "site/public", url))) throw new Error(`${fromDir}/README.md: ${href}의 zip이 없어요. node scripts/copy-assets.mjs를 다시 돌려요`);
    return url;
  }
  if (courseDir.test(fromDir) && rel.startsWith(fromDir + "/")) {
    const file = path.join(decks, rel);
    const stat = fs.statSync(file, { throwIfNoEntry: false });
    if (stat?.isFile()) return `/decks/${encodeURI(rel)}${h}`;
    if (stat?.isDirectory()) {
      if (fs.existsSync(path.join(file, "index.html"))) return `/decks/${encodeURI(rel)}/index.html${h}`;
      return "#materials";
    }
  }
  const isDir = fs.existsSync(path.join(ROOT, rel)) && fs.statSync(path.join(ROOT, rel)).isDirectory();
  return `${REPO_URL}/${isDir ? "tree" : "blob"}/main/training/${encodeURI(rel)}${h}`;
}

/** 강의마다 start.zip, 프로젝트마다 starter.zip이라 받은 폴더에서 헷갈려요. 강의나 프로젝트 이름을 앞에 붙여 저장해요. */
export const zipName = (href: string) => href.replace(/^\/(?:decks\/)?/, "").replaceAll("/", "-").replace(/^(?:extras|projects|cases)-/, "");

function cells(row: Element) {
  return row.children.filter((c): c is Element => c.type === "element" && (c.tagName === "td" || c.tagName === "th"));
}

/** 원문 구성 표의 쪽 번호를 슬라이드로 연결하고, 긴 오류·명령어 표는 좁은 화면에서 세로로 읽게 해요. */
function prepareTable(table: Element) {
  const rows: Element[] = [];
  visit(table, "element", (el) => { if (el.tagName === "tr") rows.push(el); });
  const text = (cell: Element) => cell.children[0]?.type === "text" ? cell.children[0].value.trim() : "";
  if (!rows.length) return;
  const labels = cells(rows[0]).map(text);
  if (labels.join("/") !== "파트/쪽/내용") {
    if (["해결", "원인과 해결", "고치는 법", "하는 일"].includes(labels.at(-1) ?? "")) {
      table.properties.className = ["lesson-reference"];
      for (const row of rows.slice(1)) {
        cells(row).forEach((cell, i) => { if (labels.length > 2) cell.properties.dataLabel = labels[i]; });
      }
    }
    return;
  }
  table.properties.className = ["slide-ranges"];
  for (const row of rows.slice(1)) {
    const cell = cells(row)[1];
    if (!cell) continue;
    const n = parseInt(text(cell), 10);
    if (n > 0) cell.children = [{
      type: "element", tagName: "a",
      properties: { href: `#slide-${n}`, ariaLabel: `슬라이드 ${n}쪽부터 보기` },
      children: cell.children,
    }];
  }
}

/** 수업 본문의 쪽 번호와 모바일 표에만 적용해요. */
export function rehypeSlideLinks() {
  return (tree: Root) => {
    visit(tree, "element", (el) => {
      if (el.tagName === "table") prepareTable(el);
    });
  };
}

type Mapper = (href: string) => string;

function rewrite(map: Mapper) {
  return (tree: Root) => {
    visit(tree, "element", (el: Element) => {
      const key = el.tagName === "a" ? "href" : el.tagName === "img" ? "src" : null;
      if (!key) return;
      const v = el.properties?.[key];
      if (typeof v !== "string") return;
      const nv = map(v);
      el.properties[key] = nv;
      if (el.tagName === "a" && /^https?:/.test(nv)) {
        el.properties.target = "_blank";
        el.properties.rel = ["noopener"];
      }
      if (el.tagName === "img") {
        el.properties.loading = "lazy";
        const size = publicImageSize(nv);
        if (size) Object.assign(el.properties, size);
      }
      // 폴더 링크는 여는 대신 zip을 받으니, 받는 파일이라고 링크에 적어요
      if (el.tagName === "a" && /^\/(?:decks|projects)\/.+\.zip$/.test(nv)) {
        el.properties.download = zipName(nv);
        el.children.push({ type: "text", value: " " }, { type: "element", tagName: "span", properties: { className: ["zip-tag"] }, children: [{ type: "text", value: "zip 받기" }] });
      }
    });
    // mermaid 코드 블록은 전용 도해 컨테이너로 바꿔요
    visit(tree, "element", (el: Element, i, parent) => {
      if (el.tagName !== "pre" || !parent || i === undefined) return;
      const code = el.children.find((c): c is Element => c.type === "element" && c.tagName === "code");
      const cls = (code?.properties?.className as string[] | undefined) ?? [];
      if (!code || !cls.includes("language-mermaid")) return;
      const raw = code.children
        .map((c) => (c.type === "text" ? c.value : ""))
        .join("")
        .trim();
      (parent.children as Element[])[i] = {
        type: "element",
        tagName: "figure",
        properties: { className: ["ax-mermaid"], dataMermaid: raw },
        children: [
          {
            type: "element",
            tagName: "pre",
            properties: { className: ["mermaid-fallback"] },
            children: [{ type: "text", value: raw }],
          },
        ],
      };
      return i + 1;
    });
    // 넓은 표는 가로로 밀어 볼 수 있게 감싸요
    visit(tree, "element", (el: Element, i, parent) => {
      if (el.tagName !== "table" || !parent || i === undefined) return;
      (parent.children as Element[])[i] = {
        type: "element",
        tagName: "div",
        properties: { className: ["table-wrap"] },
        children: [el],
      };
      return i + 1;
    });
  };
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type Plugin = any;
export type ReadmeOpts = { dropTitle?: boolean; plugins?: Plugin[] };

/** README.md를 읽어 본문 HTML과 첫 제목을 돌려줘요. relDir은 레포 기준 폴더예요. */
export async function renderReadme(relDir: string, opts: ReadmeOpts = { dropTitle: true }) {
  let md = fs.readFileSync(path.join(ROOT, relDir, "README.md"), "utf8");
  md = md.replace(/<!-- curriculum:(\w+) -->[\s\S]*?<!-- \/curriculum:\1 -->\n?/g, "");
  // 제작 명령이나 강사용 메모가 학생의 실습 순서로 섞이지 않게 해요.
  if (courseDir.test(relDir)) md = md.split(/^## 강사용[ \t]*$/m, 1)[0].trimEnd().replace(/(?:\n---\s*)+$/, "");
  const title = md.match(/^# (.+)$/m)?.[1]?.trim() ?? "";
  if (opts.dropTitle) md = md.replace(/^# .+\n+/m, "");
  return { title, html: await renderMarkdown(md, (h) => mapRepoLink(relDir, h), opts.plugins) };
}

/** 마크다운 글을 HTML로 바꿔요. map은 링크와 그림 주소를 바꾸는 함수예요. */
export async function renderMarkdown(md: string, map: Mapper = (h) => h, plugins: Plugin[] = []) {
  let u = unified()
    .use(remarkParse)
    // "1~5번, 6~8번"처럼 범위를 적은 물결표가 취소선이 되지 않게 해요. 취소선은 ~~두 개~~로만 그어요
    .use(remarkGfm, { singleTilde: false })
    .use(remarkRehype, { allowDangerousHtml: true })
    .use(rehypeRaw)
    .use(rehypeSlug)
    .use(rewrite, map);
  for (const p of plugins) u = u.use(p);
  const file = await u.use(rehypeHighlight).use(rehypeStringify).process(md);
  return String(file);
}

/** 글을 여러 조각으로 나눠 그리면 조각마다 제목 id를 새로 매겨서 한 페이지에 같은 id가 생겨요.
 *  seen에 이미 있는 id에는 -2, -3을 붙이고, 그 조각 안의 링크도 같이 고쳐요. 화면에 놓는 순서대로 불러요. */
export function uniqueIds(html: string, seen: Set<string>) {
  const moved = new Map<string, string>();
  const out = html.replace(/(<[a-z][^<>]*?\sid=")([^"]+)(")/gi, (_, head: string, id: string, tail: string) => {
    let to = id;
    for (let n = 2; seen.has(to); n++) to = `${id}-${n}`;
    seen.add(to);
    if (to !== id && !moved.has(id)) moved.set(id, to);
    return head + to + tail;
  });
  return moved.size ? out.replace(/(\shref="#)([^"]+)(")/g, (all, head: string, id: string, tail: string) => {
    const to = moved.get(id) ?? moved.get(decodeURIComponent(id));
    return to ? head + to + tail : all;
  }) : out;
}

/** 로드맵 레포 문서를 HTML로. 링크는 사이트 주소나 로드맵 레포 GitHub 주소로 바꿔요. */
export async function renderRoadmapMd(fromFile: string, md: string) {
  const { mapRoadmapLink } = await import("./roadmap");
  return renderMarkdown(md, (h) => mapRoadmapLink(fromFile, h));
}
