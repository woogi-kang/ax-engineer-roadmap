export type BlogCategory = "뉴스" | "팁" | "후기";
export type BlogFact = { name: string; value: string; href: string | null };
export type BlogPost = {
  slug: string;
  title: string;
  date: string;
  category: BlogCategory;
  summary: string;
  /** GitHub 아이디 */
  author: string;
  /** 화면에 보일 이름. 없으면 GitHub 아이디예요 */
  name: string;
  /** 목록의 도구 로고(lib/logos.ts의 이름). 없으면 icon, 그것도 없으면 분류 아이콘이에요 */
  logo: string | null;
  icon: string | null;
  /** 목록 맨 위에 올 때 크게 보일 그림. kinds는 세 분류를 그린 그림이에요 */
  cover: string | null;
  /** 이어서 볼 강의의 폴더 이름 */
  lesson: string | null;
  /** 제목 아래 칸에 보일 것 */
  facts: BlogFact[];
  updated: string | null;
  /** 무엇을 고쳤는지 한 문장 */
  change: string | null;
  sponsor: { what: string; terms: string } | null;
  body: string;
};
export type BlogBlock =
  | { kind: "md"; text: string }
  | { kind: "steps"; steps: { text: string; human: boolean }[] }
  | { kind: "rows"; rows: { title: string; sub: string; note: string }[] }
  | { kind: "button"; label: string; href: string };
export const CATEGORIES: BlogCategory[];
export const FACTS: Record<BlogCategory, string[]>;
export function splitPost(source: string): { meta: Record<string, string>; facts: BlogFact[]; body: string; errors: string[] };
export function splitBlocks(body: string): { blocks: BlogBlock[]; errors: string[] };
export function checkPost(slug: string, source: string): string[];
export function readPosts(root: string): BlogPost[];
