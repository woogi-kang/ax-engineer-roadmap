// 과목 소개 화면(/lectures/<slug>/)의 글이에요. 글은 content/course-intro.json에서 고쳐요.
import intros from "../content/course-intro.json";
import { load, getChapter, type Stage } from "./content";

type Intro = { slug: string; title: string; desc: string; intro: string; can: string[]; before: string[]; beforeText: string; faq: [question: string, answer: string, dir: string][] };
const all = Object.fromEntries(Object.entries(intros).filter(([k]) => !k.startsWith("_"))) as unknown as Record<string, Intro>;

/** 주소의 slug로 과목을 찾아요. */
export const stageOf = (slug: string) => load().stages.find((s) => s.href === `/lectures/${slug}/`)!;
export const slugOf = (s: Stage) => s.href.split("/")[2];

export function courseIntro(s: Stage) {
  const c = all[s.title];
  const fill = (t: string) => t.replaceAll("{n}", String(s.count));
  return {
    title: fill(c.title),
    desc: fill(c.desc),
    intro: fill(c.intro),
    can: c.can,
    beforeText: c.beforeText,
    before: c.before.map((slug) => {
      const b = stageOf(slug);
      if (!b) throw new Error(`과목 소개 ${s.title}: 없는 과목 ${slug}`);
      return b;
    }),
    faq: c.faq.map(([q, a, dir]) => ({ q, a, from: getChapter(dir) })),
  };
}
