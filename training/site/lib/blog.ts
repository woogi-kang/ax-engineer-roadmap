// 블로그 글을 화면에 쓸 값으로 바꿔요. 글은 training/blog/<이름>/README.md에서 고쳐요.
import { load, ROOT } from "./content";
import { readPosts, splitBlocks, type BlogBlock, type BlogCategory, type BlogPost } from "./blog-files.mjs";
import { rehypeLesson } from "./lesson";
import { chapterLogo, LOGOS, type LogoKey } from "./logos";
import { mapRepoLink, renderMarkdown } from "./markdown";
import { joinDescription } from "./seo-text";
import { REPO_URL } from "./site";

export { CATEGORIES } from "./blog-files.mjs";
export type { BlogPost } from "./blog-files.mjs";

export const KIND_IC: Record<BlogCategory, string> = { 뉴스: "newspaper", 팁: "lightbulb", 후기: "flask-conical" };

let cache: BlogPost[] | null = null;
export const posts = () => (cache ??= readPosts(ROOT));

export function getPost(slug: string) {
  const post = posts().find((p) => p.slug === slug);
  if (!post) throw new Error(`없는 블로그 글 ${slug}`);
  return post;
}

/** 글에 적힌 주소는 https나 사이트 안 주소만 받아요. 한글과 띄어쓰기는 주소 글자로 바꾸고, 이미 바꾼 %는 그대로 둬요. */
export function safeHref(href: string) {
  if (!/^(?:https:\/\/|\/(?!\/)|#)/.test(href)) throw new Error(`블로그 글에 쓸 수 없는 주소 ${href}`);
  return encodeURI(href).replace(/%25/g, "%");
}
export const postHref = (p: Pick<BlogPost, "slug">) => `/blog/${encodeURIComponent(p.slug)}/`;
/** 목록과 첫 화면에 적는 짧은 날짜, "12.28" */
export const shortDate = (d: string) => d.slice(5).replace("-", ".");

/** 첫 문단에서 마크다운 기호를 뺀 글 */
const firstLine = (md: string) => md.trim().split(/\n\s*\n/)[0].replace(/!?\[([^\]]*)\]\([^)]*\)/g, "$1").replace(/[`*]/g, "").replace(/\s+/g, " ");
/** 검색 결과에 보일 설명. 한 줄 설명에 첫 문단을 이어요. */
export const postDescription = (p: BlogPost) => joinDescription([p.summary, firstLine(p.body)]);

/** 글의 로고. 이름이 틀리면 빌드를 멈춰요 */
export function postLogo(p: BlogPost): LogoKey | null {
  if (!p.logo) return null;
  if (!(p.logo in LOGOS)) throw new Error(`blog/${p.slug}: 없는 로고 ${p.logo}. lib/logos.ts의 이름을 써요`);
  return p.logo as LogoKey;
}
export const postIcon = (p: BlogPost) => p.icon ?? KIND_IC[p.category];
export const coverSrc = (p: BlogPost) => (p.cover?.startsWith("./") ? safeHref(`/blog/${p.slug}/${p.cover.slice(2)}`) : null);

/** 이어서 볼 강의 */
export function postLesson(p: BlogPost) {
  if (!p.lesson) return null;
  const c = load().chapters.find((x) => x.dir === p.lesson);
  if (!c) throw new Error(`blog/${p.slug}: 없는 강의 ${p.lesson}`);
  return { href: `/chapters/${encodeURIComponent(c.dir)}/`, title: c.title, label: c.label, logo: chapterLogo(c.no, c.track, c.dir) };
}

export type PostBlock = Exclude<BlogBlock, { kind: "md" }> | { kind: "html"; html: string };

/** 제목 태그 안의 글만 */
const plain = (h: string) => h.split("<").map((s, i) => (i ? s.slice(s.indexOf(">") + 1) : s)).join("").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#x?27;|&#39;/g, "'").replace(/&amp;/g, "&").trim();

/** 본문을 칸으로 나눠 그리고, "이 글의 차례"에 쓸 절 제목을 모아요. */
export async function renderPost(p: BlogPost): Promise<{ blocks: PostBlock[]; toc: { id: string; text: string }[] }> {
  const map = (href: string) => mapRepoLink(`blog/${p.slug}`, href);
  const toc: { id: string; text: string }[] = [];
  const blocks: PostBlock[] = [];
  for (const b of splitBlocks(p.body).blocks) {
    if (b.kind === "button") blocks.push({ ...b, href: safeHref(map(b.href)) });
    else if (b.kind !== "md") blocks.push(b);
    else {
      const html = await renderMarkdown(b.text, map, [rehypeLesson]);
      for (const [, id, inner] of html.matchAll(/<h2 id="([^"]*)"[^>]*>([\s\S]*?)<\/h2>/g)) {
        if (toc.some((x) => x.id === id)) throw new Error(`blog/${p.slug}: 같은 절 제목이 두 번 있어요: ${plain(inner)}`);
        toc.push({ id, text: plain(inner) });
      }
      blocks.push({ kind: "html", html });
    }
  }
  return { blocks, toc };
}

const file = (p: BlogPost) => `training/blog/${encodeURIComponent(p.slug)}/README.md`;
/** 새 변경은 dev로 받아요(CONTRIBUTING.md). 레포에 쓰기 권한이 없으면 GitHub이 포크를 만들어 줘요. */
export const editUrl = (p: BlogPost) => `${REPO_URL}/edit/dev/${file(p)}`;
export const historyUrl = (p: BlogPost) => `${REPO_URL}/commits/dev/${file(p)}`;
export const authorUrl = (p: BlogPost) => `https://github.com/${encodeURIComponent(p.author)}`;
export const PROPOSE_URL = `${REPO_URL}/issues/new?template=blog-proposal.yml`;
export const GUIDE_URL = `${REPO_URL}/blob/main/training/blog/README.md`;
export const DISCUSS_URL = `${REPO_URL}/discussions`;
export const BLOG_FEED = "/blog/feed.xml";
